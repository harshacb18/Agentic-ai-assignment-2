"""Central configuration for PaperLens AI.

Secrets (API keys) are read *only* from environment variables / ``.env``.  They are
never written to disk by the application and never rendered in the UI.  All other
settings can be overridden at runtime through the Settings page, which persists
them to ``data/runtime/settings.json``.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", DATA_DIR / "uploads")).resolve()
CHROMA_DIR = Path(os.getenv("CHROMA_DIR", DATA_DIR / "chroma")).resolve()
RUNTIME_DIR = DATA_DIR / "runtime"
DOCS_DIR = PROJECT_ROOT / "docs"
# Sample documents and synthetic fixtures ship with the repository, so they are resolved
# relative to the project rather than DATA_DIR (which may be a writable volume).
SAMPLE_DIR = Path(os.getenv("SAMPLE_DIR", PROJECT_ROOT / "data" / "sample_papers")).resolve()
SYNTHETIC_DIR = Path(os.getenv("SYNTHETIC_DIR", PROJECT_ROOT / "data" / "synthetic_fixtures")).resolve()
DB_PATH = Path(os.getenv("PAPERLENS_DB", DATA_DIR / "paperlens.db")).resolve()
SETTINGS_FILE = RUNTIME_DIR / "settings.json"

PROMPT_DIR = PROJECT_ROOT / "prompts"

# Load .env from the project root (never committed).  ``override=False`` keeps
# real environment variables authoritative in containers/CI.
load_dotenv(PROJECT_ROOT / ".env", override=False)

for _directory in (DATA_DIR, UPLOAD_DIR, CHROMA_DIR, RUNTIME_DIR, SAMPLE_DIR, SYNTHETIC_DIR):
    _directory.mkdir(parents=True, exist_ok=True)

PROVIDERS: tuple[str, ...] = ("mock", "gemini", "groq", "openai", "ollama")

#: Suggested default models.  These are *documentation defaults*, not hard-coded
#: requirements: every provider/model pair can be overridden with LLM_MODEL.
SUGGESTED_MODELS: dict[str, list[str]] = {
    "mock": ["deterministic-extractive-v1"],
    "gemini": ["gemini-2.0-flash", "gemini-2.5-flash", "gemini-1.5-flash"],
    "groq": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768"],
    "openai": ["gpt-4o-mini", "gpt-4o", "gpt-4.1-mini"],
    "ollama": ["llama3.1", "qwen2.5", "mistral"],
}

DEFAULT_MODEL: dict[str, str] = {provider: models[0] for provider, models in SUGGESTED_MODELS.items()}

_ENV_API_KEY_NAMES: dict[str, tuple[str, ...]] = {
    "gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY", "LLM_API_KEY"),
    "groq": ("GROQ_API_KEY", "LLM_API_KEY"),
    "openai": ("OPENAI_API_KEY", "LLM_API_KEY"),
    "ollama": (),
    "mock": (),
}

_DEFAULT_BASE_URL: dict[str, str] = {
    "openai": "https://api.openai.com/v1",
    "groq": "https://api.groq.com/openai/v1",
    "ollama": "http://127.0.0.1:11434",
    "gemini": "https://generativelanguage.googleapis.com/v1beta",
}

#: Keys that may be persisted by the Settings page.  Never secrets.
PERSISTABLE_FIELDS: tuple[str, ...] = (
    "llm_provider",
    "llm_model",
    "temperature",
    "timeout_seconds",
    "max_retries",
    "embedding_backend",
    "embedding_model",
    "chunk_size",
    "chunk_overlap",
    "top_k",
    "relevance_threshold",
    "max_revisions",
    "max_retrieval_attempts",
    "per_paper_k",
    "max_upload_mb",
    "max_papers_per_request",
    "allow_external_llm",
    "ocr_warning_threshold",
)


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ[name])
    except (KeyError, ValueError):
        return default


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ[name])
    except (KeyError, ValueError):
        return default


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    """Runtime configuration shared by every module."""

    llm_provider: str = field(default_factory=lambda: os.getenv("LLM_PROVIDER", "mock").strip().lower())
    llm_model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "").strip())
    temperature: float = field(default_factory=lambda: _env_float("LLM_TEMPERATURE", 0.1))
    timeout_seconds: int = field(default_factory=lambda: _env_int("LLM_TIMEOUT_SECONDS", 60))
    max_retries: int = field(default_factory=lambda: _env_int("LLM_MAX_RETRIES", 2))

    embedding_backend: str = field(default_factory=lambda: os.getenv("EMBEDDING_BACKEND", "auto").strip().lower())
    embedding_model: str = field(
        default_factory=lambda: os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2").strip()
    )

    chunk_size: int = field(default_factory=lambda: _env_int("CHUNK_SIZE", 1000))
    chunk_overlap: int = field(default_factory=lambda: _env_int("CHUNK_OVERLAP", 175))

    top_k: int = field(default_factory=lambda: _env_int("TOP_K", 6))
    per_paper_k: int = field(default_factory=lambda: _env_int("PER_PAPER_K", 4))
    relevance_threshold: float = field(default_factory=lambda: _env_float("RELEVANCE_THRESHOLD", 0.05))

    max_revisions: int = field(default_factory=lambda: _env_int("MAX_REVISIONS", 3))
    max_retrieval_attempts: int = field(default_factory=lambda: _env_int("MAX_RETRIEVAL_ATTEMPTS", 3))

    max_upload_mb: int = field(default_factory=lambda: _env_int("MAX_UPLOAD_MB", 25))
    max_papers_per_request: int = field(default_factory=lambda: _env_int("MAX_PAPERS_PER_REQUEST", 6))
    allow_external_llm: bool = field(default_factory=lambda: _env_bool("ALLOW_EXTERNAL_LLM", True))
    ocr_warning_threshold: int = field(default_factory=lambda: _env_int("OCR_WARNING_THRESHOLD", 80))

    # ------------------------------------------------------------------ helpers
    @property
    def resolved_model(self) -> str:
        return self.llm_model or DEFAULT_MODEL.get(self.llm_provider, "unknown")

    @property
    def embedding_key(self) -> str:
        return f"{self.embedding_backend}:{self.embedding_model}:{self.chunk_size}:{self.chunk_overlap}"

    def api_key(self, provider: str | None = None) -> str | None:
        for name in _ENV_API_KEY_NAMES.get(provider or self.llm_provider, ()):
            value = os.getenv(name)
            if value:
                return value
        return None

    def base_url(self, provider: str | None = None) -> str:
        provider = provider or self.llm_provider
        env_name = f"{provider.upper()}_BASE_URL" if provider != "openai" else "OPENAI_BASE_URL"
        return (os.getenv(env_name) or _DEFAULT_BASE_URL.get(provider, "")).rstrip("/")

    def llm_status(self) -> dict[str, Any]:
        """Safe, secret-free description of the configured LLM provider."""
        provider = self.llm_provider if self.llm_provider in PROVIDERS else "unknown"
        needs_key = provider in {"gemini", "groq", "openai"}
        key = self.api_key() if provider in PROVIDERS else None
        return {
            "provider": provider,
            "model": self.resolved_model,
            "base_url": self.base_url() if provider in {"openai", "groq", "ollama", "gemini"} else "",
            "requires_api_key": needs_key,
            "api_key_configured": bool(key),
            "ready": (not needs_key) or bool(key),
            "external": provider not in {"mock"},
            "offline_capable": provider in {"mock", "ollama"},
        }

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    def validate(self) -> list[str]:
        problems: list[str] = []
        if self.llm_provider not in PROVIDERS:
            problems.append(f"Unknown LLM provider '{self.llm_provider}'.")
        if self.chunk_overlap >= self.chunk_size:
            problems.append("Chunk overlap must be smaller than chunk size.")
        if self.top_k < 1:
            problems.append("top_k must be >= 1.")
        if not 0 <= self.relevance_threshold <= 1:
            problems.append("relevance_threshold must be within [0, 1].")
        if not 1 <= self.max_revisions <= 10:
            problems.append("max_revisions must be within [1, 10].")
        return problems


def _load_overrides() -> dict[str, Any]:
    if not SETTINGS_FILE.exists():
        return {}
    try:
        raw = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(raw, dict):
        return {}
    return {key: value for key, value in raw.items() if key in PERSISTABLE_FIELDS}


_CACHED: Settings | None = None


def get_settings(reload: bool = False) -> Settings:
    """Return the process-wide settings object (env + persisted overrides)."""
    global _CACHED
    if _CACHED is not None and not reload:
        return _CACHED
    overrides = _load_overrides()
    if overrides:
        allowed = {f.name for f in fields(Settings)}
        clean = {k: v for k, v in overrides.items() if k in allowed}
        settings = Settings(**{**Settings().__dict__, **clean})
    else:
        settings = Settings()
    if settings.llm_model == "":
        settings.llm_model = DEFAULT_MODEL.get(settings.llm_provider, "")
    _CACHED = settings
    return settings


def save_settings(updates: dict[str, Any]) -> Settings:
    """Persist non-secret settings overrides and refresh the cache."""
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    current = _load_overrides()
    for key, value in updates.items():
        if key in PERSISTABLE_FIELDS:
            current[key] = value
    SETTINGS_FILE.write_text(json.dumps(current, indent=2, sort_keys=True), encoding="utf-8")
    return get_settings(reload=True)


def reset_settings() -> Settings:
    if SETTINGS_FILE.exists():
        SETTINGS_FILE.unlink()
    return get_settings(reload=True)


def ensure_dirs() -> None:
    for directory in (DATA_DIR, UPLOAD_DIR, CHROMA_DIR, RUNTIME_DIR):
        directory.mkdir(parents=True, exist_ok=True)
