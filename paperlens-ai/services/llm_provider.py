"""Configurable LLM provider abstraction with a deterministic offline engine.

Providers: Google Gemini, Groq, any OpenAI-compatible endpoint, local Ollama and a
built-in deterministic engine (``mock``) that makes the whole application usable and
testable without credentials or network access.

Every structured call is validated against a Pydantic schema with bounded retries.
API keys are read from the environment only and never logged.
"""

from __future__ import annotations

import json
import re
import time
from typing import Any, TypeVar

import requests
from pydantic import BaseModel, ValidationError

from config.settings import Settings, get_settings
from services.security import redact_secrets

T = TypeVar("T", bound=BaseModel)

_JSON_BLOCK = re.compile(r"\{.*\}", re.S)


class LLMError(RuntimeError):
    """Raised when the provider cannot produce a valid structured response."""


def extract_json(text: str) -> dict[str, Any]:
    """Pull a JSON object out of a model response (handles ```json fences and prose)."""
    if not text:
        raise ValueError("empty response")
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```[a-zA-Z]*\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        data = json.loads(cleaned)
        if isinstance(data, dict):
            return data
        raise ValueError("top-level JSON is not an object")
    except json.JSONDecodeError:
        match = _JSON_BLOCK.search(cleaned)
        if not match:
            raise ValueError("no JSON object found in response") from None
        data = json.loads(match.group(0))
        if not isinstance(data, dict):
            raise ValueError("top-level JSON is not an object")
        return data


# --------------------------------------------------------------------------- mock
class MockEngine:
    """Deterministic structured "LLM" used offline.

    It does not invent research content: it reformats facts that the calling agent
    already extracted from retrieved evidence.  For verification it echoes the
    deterministic rule-based verdicts, so no claim is ever approved by the mock.
    """

    name = "mock"
    model = "deterministic-extractive-v1"

    def __call__(self, task: str, schema: type[BaseModel], context: dict[str, Any]) -> dict[str, Any]:
        if task == "query_plan":
            return self._query_plan(context)
        if task == "verification":
            return self._verification(context)
        if task == "narrative":
            return {"narrative": self._narrative(context)}
        if task == "verdict":
            return self._verification(context)
        return {}

    @staticmethod
    def _query_plan(context: dict[str, Any]) -> dict[str, Any]:
        query = str(context.get("query", "")).strip()
        dimensions: list[str] = list(context.get("dimensions", []))
        phrases = {
            "objective": "research objective problem statement aims",
            "methodology": "proposed methodology algorithm model architecture",
            "dataset": "dataset data collection sample size records",
            "experimental_setup": "experimental setup training environment protocol",
            "evaluation_metrics": "evaluation metrics accuracy precision recall f1",
            "reported_results": "reported results accuracy performance table",
            "strengths": "advantages strengths performance benefits",
            "limitations": "limitations weaknesses drawbacks threats to validity",
            "research_gap": "future work open challenges research gaps",
            "computational_requirements": "computational cost training time hardware",
        }
        queries = [query] if query else []
        for dimension in dimensions:
            queries.append(f"{dimension.replace('_', ' ')} {phrases.get(dimension, dimension)} {query}".strip())
        seen: list[str] = []
        for item in queries:
            if item and item not in seen:
                seen.append(item)
        return {"queries": seen[:12], "dimensions": dimensions}

    @staticmethod
    def _verification(context: dict[str, Any]) -> dict[str, Any]:
        verdicts = []
        for item in context.get("deterministic_verdicts", []):
            verdicts.append(
                {
                    "claim_id": item.get("claim_id"),
                    "status": item.get("status"),
                    "reason": item.get("reason", ""),
                    "suggested_correction": item.get("suggested_correction"),
                }
            )
        return {"verdicts": verdicts}

    @staticmethod
    def _narrative(context: dict[str, Any]) -> str:
        title = context.get("title", "")
        points: list[str] = context.get("points", [])
        if not points and context.get("claims"):
            points = [claim.get("text", "") for claim in context["claims"]]
        header = f"{title}\n\n" if title else ""
        if not points:
            return header + "No verified evidence was available for this section."
        body = "\n".join(f"- {point}" for point in points if point)
        return header + body


# ----------------------------------------------------------------------- providers
class BaseProvider:
    name = "base"
    json_mode = False

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.model = settings.resolved_model
        self.timeout = settings.timeout_seconds
        self.max_retries = max(0, settings.max_retries)

    # -- transport -------------------------------------------------------------
    def _post(self, url: str, payload: dict[str, Any], headers: dict[str, str] | None = None) -> dict[str, Any]:
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = requests.post(url, json=payload, headers=headers or {}, timeout=self.timeout)
                if response.status_code == 429 or 500 <= response.status_code < 600:
                    raise LLMError(f"provider temporarily unavailable (HTTP {response.status_code})")
                if response.status_code in (401, 403):
                    raise LLMError("authentication failed — check the configured API key")
                if response.status_code == 404:
                    raise LLMError(f"endpoint or model not found (HTTP 404) for model '{self.model}'")
                if response.status_code >= 400:
                    raise LLMError(f"provider rejected the request (HTTP {response.status_code})")
                return response.json()
            except (requests.RequestException, LLMError, ValueError) as exc:
                last_error = exc
                if isinstance(exc, LLMError) and "authentication failed" in str(exc):
                    raise
                if isinstance(exc, LLMError) and "not found" in str(exc):
                    raise
                if attempt >= self.max_retries:
                    break
                time.sleep(min(4.0, 0.6 * (2**attempt)))
        raise LLMError(redact_secrets(f"LLM request failed: {last_error}"))

    def _get(self, url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
        response = requests.get(url, headers=headers or {}, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    # -- API -------------------------------------------------------------------
    def complete(self, system: str, user: str) -> str:  # pragma: no cover - interface
        raise NotImplementedError

    def complete_json(
        self,
        task: str,
        schema: type[T],
        context: dict[str, Any] | None = None,
        system: str = "",
        user: str = "",
    ) -> T:
        instruction = (
            "\n\nReturn ONLY a single valid JSON object that matches the requested schema. "
            "No markdown fences, no commentary."
        )
        last_error = ""
        for attempt in range(self.max_retries + 1):
            prompt = user if attempt == 0 else (
                user
                + f"\n\nYour previous reply was rejected: {last_error}. "
                "Return a corrected JSON object only."
            )
            raw = self.complete(system + instruction, prompt)
            try:
                return schema.model_validate(extract_json(raw))
            except (ValueError, ValidationError) as exc:
                last_error = redact_secrets(str(exc))[:400]
        raise LLMError(f"Could not obtain a valid '{schema.__name__}' response: {last_error}")

    def test_connection(self) -> tuple[bool, str]:
        raise NotImplementedError

    def describe(self) -> dict[str, Any]:
        return {"provider": self.name, "model": self.model, "external": self.name != "mock"}


class MockProvider(BaseProvider):
    name = "mock"

    def __init__(self, settings: Settings) -> None:
        super().__init__(settings)
        self.model = "deterministic-extractive-v1"
        self.engine = MockEngine()

    def complete(self, system: str, user: str) -> str:  # not used for structured calls
        return json.dumps({"narrative": "Deterministic offline engine: narrative generated from evidence."})

    def complete_json(
        self,
        task: str,
        schema: type[T],
        context: dict[str, Any] | None = None,
        system: str = "",
        user: str = "",
    ) -> T:
        payload = self.engine(task, schema, context or {})
        return schema.model_validate(payload)

    def test_connection(self) -> tuple[bool, str]:
        return True, "Deterministic offline engine active — no network calls, no API key required."


class GeminiProvider(BaseProvider):
    name = "gemini"

    def _url(self) -> str:
        return f"{self.settings.base_url('gemini')}/models/{self.model}:generateContent"

    def complete(self, system: str, user: str) -> str:
        key = self.settings.api_key("gemini")
        if not key:
            raise LLMError("GEMINI_API_KEY (or GOOGLE_API_KEY) is not set.")
        payload = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {
                "temperature": self.settings.temperature,
                "responseMimeType": "application/json",
            },
        }
        data = self._post(self._url(), payload, headers={"x-goog-api-key": key})
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError) as exc:
            raise LLMError(f"Unexpected Gemini response shape: {exc}") from exc

    def test_connection(self) -> tuple[bool, str]:
        try:
            self.complete("You are a health check.", "Reply with {\"ok\": true}.")
            return True, f"Connected to Gemini model '{self.model}'."
        except LLMError as exc:
            return False, str(exc)


class OpenAICompatibleProvider(BaseProvider):
    name = "openai"

    def _url(self) -> str:
        base = self.settings.base_url(self.name)
        return f"{base}/chat/completions"

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        key = self.settings.api_key(self.name)
        if key:
            headers["Authorization"] = f"Bearer {key}"
        return headers

    def complete(self, system: str, user: str) -> str:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self.settings.temperature,
            "response_format": {"type": "json_object"},
        }
        data = self._post(self._url(), payload, headers=self._headers())
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise LLMError(f"Unexpected OpenAI-compatible response shape: {exc}") from exc

    def test_connection(self) -> tuple[bool, str]:
        if self.name == "openai" and not self.settings.api_key("openai"):
            return False, "OPENAI_API_KEY is not set."
        try:
            self.complete("You are a health check.", "Return {\"ok\": true}.")
            return True, f"Connected to {self.name} model '{self.model}'."
        except LLMError as exc:
            return False, str(exc)


class GroqProvider(OpenAICompatibleProvider):
    name = "groq"


class OllamaProvider(OpenAICompatibleProvider):
    name = "ollama"

    def test_connection(self) -> tuple[bool, str]:
        try:
            data = self._get(f"{self.settings.base_url('ollama')}/api/tags")
            models = [m.get("name") for m in data.get("models", [])]
            if models and self.model not in models:
                return True, (
                    f"Ollama reachable at {self.settings.base_url('ollama')}, but model '{self.model}' "
                    f"is not pulled. Available: {', '.join(models[:6])}. Run: ollama pull {self.model}"
                )
            return True, f"Ollama reachable with model '{self.model}'."
        except Exception as exc:
            return False, f"Could not reach Ollama at {self.settings.base_url('ollama')}: {exc}"


_PROVIDERS: dict[str, type[BaseProvider]] = {
    "mock": MockProvider,
    "gemini": GeminiProvider,
    "groq": GroqProvider,
    "openai": OpenAICompatibleProvider,
    "ollama": OllamaProvider,
}


def get_provider(settings: Settings | None = None) -> BaseProvider:
    settings = settings or get_settings()
    provider_cls = _PROVIDERS.get(settings.llm_provider)
    if provider_cls is None:
        raise LLMError(
            f"Unknown LLM provider '{settings.llm_provider}'. Use one of: {', '.join(_PROVIDERS)}."
        )
    return provider_cls(settings)


def provider_health(settings: Settings | None = None) -> dict[str, Any]:
    """Never raises: returns a UI-safe health description."""
    settings = settings or get_settings()
    status = settings.llm_status()
    try:
        provider = get_provider(settings)
    except LLMError as exc:
        return {**status, "ok": False, "message": str(exc)}
    if settings.llm_provider in {"gemini", "groq", "openai"} and not settings.api_key():
        return {
            **status,
            "ok": False,
            "message": f"No API key found for '{settings.llm_provider}'. Set it in .env and restart, "
            "or switch to the deterministic engine / Ollama.",
        }
    try:
        ok, message = provider.test_connection()
    except Exception as exc:  # pragma: no cover - network dependent
        ok, message = False, f"Connection test failed: {exc}"
    return {**status, "ok": ok, "message": redact_secrets(message)}
