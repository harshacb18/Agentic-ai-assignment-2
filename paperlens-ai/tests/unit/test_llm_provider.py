"""Provider abstraction, structured output validation and safe failure modes."""

from __future__ import annotations

import pytest

from config.settings import Settings
from schemas.models import NarrativeOut, QueryPlan, StructuredVerdict
from services.llm_provider import LLMError, MockProvider, extract_json, get_provider, provider_health


def test_mock_provider_generates_query_plan(settings: Settings):
    provider = MockProvider(settings)
    plan = provider.complete_json(
        "query_plan", QueryPlan, {"query": "compare accuracy", "dimensions": ["dataset", "reported_results"]}
    )
    assert isinstance(plan, QueryPlan)
    assert plan.queries[0] == "compare accuracy"
    assert "dataset" in plan.dimensions


def test_mock_provider_narrative(settings: Settings):
    provider = MockProvider(settings)
    out = provider.complete_json("narrative", NarrativeOut, {"title": "Summary", "points": ["a", "b"]})
    assert "Summary" in out.narrative
    assert "- a" in out.narrative


def test_mock_verification_echoes_deterministic_verdicts(settings: Settings):
    provider = MockProvider(settings)
    verdicts = [{"claim_id": "CLM-1", "status": "VERIFIED", "reason": "ok"}]
    out = provider.complete_json("verification", StructuredVerdict, {"deterministic_verdicts": verdicts})
    assert out.verdicts[0]["claim_id"] == "CLM-1"
    assert out.verdicts[0]["status"] == "VERIFIED"
    assert out.verdicts[0]["reason"] == "ok"


def test_mock_provider_requires_no_credentials(settings: Settings):
    provider = MockProvider(settings)
    ok, message = provider.test_connection()
    assert ok
    assert "offline" in message.lower()
    assert get_provider(settings).name == "mock"


def test_extract_json_handles_fenced_output():
    assert extract_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert extract_json('Here you go: {"a": 2} thanks') == {"a": 2}


def test_extract_json_rejects_non_json():
    with pytest.raises(ValueError):
        extract_json("no json here")


def test_unknown_provider_is_rejected():
    settings = Settings(llm_provider="not-a-provider", embedding_backend="hashing")
    with pytest.raises(LLMError):
        get_provider(settings)


def test_hosted_provider_without_key_is_not_ready():
    settings = Settings(llm_provider="gemini", llm_model="gemini-2.0-flash", embedding_backend="hashing")
    status = provider_health(settings)
    assert status["requires_api_key"] is True
    assert status["ok"] is False
    assert "API key" in status["message"]


def test_provider_status_never_exposes_secrets(monkeypatch, settings: Settings):
    monkeypatch.setenv("GEMINI_API_KEY", "AIzaSySUPERSECRETKEYVALUE12345")
    status = provider_health(Settings(llm_provider="gemini", llm_model="gemini-2.0-flash", embedding_backend="hashing"))
    assert status["api_key_configured"] is True
    assert "SUPERSECRET" not in str(status)
