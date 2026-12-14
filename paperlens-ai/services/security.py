"""File validation, safe paths and log redaction."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from rag.pdf_loader import SUPPORTED_EXTENSIONS

MAX_FILENAME_LENGTH = 120
_SAFE_CHARS = re.compile(r"[^A-Za-z0-9._\- ]+")
_SECRET_PATTERNS = [
    re.compile(r"(AIza[0-9A-Za-z\-_]{20,})"),  # Google API keys
    re.compile(r"(gsk_[0-9A-Za-z]{20,})"),  # Groq keys
    re.compile(r"(sk-[0-9A-Za-z\-_]{16,})"),  # OpenAI-style keys
    re.compile(r"(?i)(api[_-]?key\"?\s*[:=]\s*\"?)([A-Za-z0-9\-_]{12,})"),
    re.compile(r"(?i)(bearer\s+)([A-Za-z0-9\-._~+/]{12,})"),
]


class UnsafePathError(ValueError):
    pass


def sanitize_filename(filename: str) -> str:
    """Return a safe, path-traversal-free filename with a supported extension."""
    raw = Path(str(filename)).name  # strips any directory component (C:\\, ../, ...)
    raw = unicodedata.normalize("NFKD", raw)
    raw = _SAFE_CHARS.sub("_", raw).strip(" ._")
    if not raw:
        raw = "document"
    stem, suffix = Path(raw).stem, Path(raw).suffix.lower()
    if len(stem) > MAX_FILENAME_LENGTH:
        stem = stem[:MAX_FILENAME_LENGTH]
    return f"{stem}{suffix}"


def validate_upload(filename: str, size_bytes: int, max_mb: int = 25) -> tuple[str, list[str]]:
    """Validate an uploaded file; returns (safe_filename, problems)."""
    problems: list[str] = []
    safe = sanitize_filename(filename)
    suffix = Path(safe).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        problems.append(f"Unsupported file type '{suffix or 'none'}'. Allowed: PDF, TXT, MD.")
    if size_bytes <= 0:
        problems.append("File is empty.")
    if size_bytes > max_mb * 1024 * 1024:
        problems.append(f"File is larger than the {max_mb} MB limit.")
    return safe, problems


def ensure_inside(base: Path, candidate: Path) -> Path:
    """Resolve *candidate* and guarantee it stays inside *base*."""
    base = Path(base).resolve()
    resolved = Path(candidate).resolve()
    if base != resolved and base not in resolved.parents:
        raise UnsafePathError(f"Refusing to access path outside the workspace: {candidate}")
    return resolved


def redact_secrets(text: str) -> str:
    """Remove anything that looks like a credential before it reaches a log or the UI."""
    if not text:
        return ""
    cleaned = text
    for pattern in _SECRET_PATTERNS:
        if pattern.groups >= 2:
            cleaned = pattern.sub(lambda m: m.group(1) + "***redacted***", cleaned)
        else:
            cleaned = pattern.sub("***redacted***", cleaned)
    return cleaned


def safe_summary(text: str, limit: int = 280) -> str:
    """One-line, redacted, length-limited summary safely shown in logs/UI."""
    flat = " ".join(redact_secrets(str(text)).split())
    if len(flat) <= limit:
        return flat
    return flat[: limit - 1] + "…"
