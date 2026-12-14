"""Filename handling, upload validation, path traversal and log redaction."""

from __future__ import annotations

from pathlib import Path

import pytest

from services.security import (
    UnsafePathError,
    ensure_inside,
    redact_secrets,
    sanitize_filename,
    validate_upload,
)


@pytest.mark.parametrize(
    "raw,expected_suffix",
    [
        ("../../etc/passwd.pdf", ".pdf"),
        ("C:\\Users\\me\\paper.pdf", ".pdf"),
        ("normal name.PDF", ".pdf"),
        ("weird<>name?.md", ".md"),
    ],
)
def test_sanitize_filename_strips_paths(raw, expected_suffix):
    safe = sanitize_filename(raw)
    assert "/" not in safe and "\\" not in safe
    assert safe.endswith(expected_suffix)
    assert ".." not in safe


def test_validate_upload_rejects_unsupported_and_oversized():
    _, problems = validate_upload("notes.docx", 10)
    assert problems and "Unsupported" in problems[0]

    _, problems = validate_upload("big.pdf", 30 * 1024 * 1024, max_mb=1)
    assert problems and "larger" in problems[0]

    _, problems = validate_upload("empty.pdf", 0)
    assert problems


def test_validate_upload_accepts_supported_files():
    safe, problems = validate_upload("Paper 1.pdf", 1024)
    assert not problems
    assert safe.endswith(".pdf")


def test_ensure_inside_blocks_traversal(tmp_path: Path):
    base = tmp_path / "uploads"
    base.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("secret", encoding="utf-8")
    with pytest.raises(UnsafePathError):
        ensure_inside(base, outside)
    assert ensure_inside(base, base / "ok.txt").name == "ok.txt"


def test_redact_secrets_removes_key_patterns():
    text = (
        "key sk-abcdefghijklmnopqrstuvwxyz and AIzaSyDUMMYKEYDUMMYKEYDUMMYKEY and "
        "gsk_abcdefghijklmnopqrstuvwxyz012345"
    )
    cleaned = redact_secrets(text)
    assert "sk-abcdefghijklmnopqrstuvwxyz" not in cleaned
    assert "AIzaSy" not in cleaned
    assert "gsk_abcdefghijklmnop" not in cleaned
    assert "redacted" in cleaned


def test_redact_keeps_ordinary_text():
    text = "The model reports 98.0 percent accuracy on CIC-IDS2017."
    assert redact_secrets(text) == text
