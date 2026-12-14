"""PDF / text extraction, page metadata and failure handling."""

from __future__ import annotations

from pathlib import Path

import fitz
import pytest
from reportlab.pdfgen import canvas

from rag.pdf_loader import DocumentError, load_document, load_pdf, load_text_document


def make_pdf(path: Path, pages: list[str]) -> Path:
    pdf = canvas.Canvas(str(path))
    for text in pages:
        y = 760
        for line in text.split("\n"):
            pdf.drawString(60, y, line)
            y -= 16
        pdf.showPage()
    pdf.save()
    return path


def test_pdf_pages_and_numbers_preserved(tmp_path: Path):
    path = make_pdf(
        tmp_path / "paper.pdf",
        [
            "Network Intrusion Detection with Convolutional Networks\nA. Author, B. Author",
            "3. Methodology\nWe train a CNN on CIC-IDS2017 flows.",
            "6. Results\nThe model reaches an accuracy of 91.2 percent.",
        ],
    )
    document = load_pdf(path)
    assert document.page_count == 3
    assert [page.page_number for page in document.pages] == [1, 2, 3]
    assert "CNN" in document.pages[1].text
    assert "91.2" in document.pages[2].text


def test_pdf_without_extractable_text_is_rejected(tmp_path: Path):
    path = tmp_path / "scanned.pdf"
    pdf = canvas.Canvas(str(path))
    pdf.rect(100, 100, 200, 200)
    pdf.showPage()
    pdf.save()
    with pytest.raises(DocumentError):
        load_pdf(path)


def test_corrupted_pdf_raises_document_error(tmp_path: Path):
    path = tmp_path / "broken.pdf"
    path.write_bytes(b"%PDF-1.4 not really a pdf")
    with pytest.raises(DocumentError):
        load_pdf(path)


def test_password_protected_pdf_is_reported(tmp_path: Path):
    source = make_pdf(tmp_path / "plain.pdf", ["Introduction\ntext about detection models."])
    locked = tmp_path / "locked.pdf"
    document = fitz.open(source)
    document.save(str(locked), encryption=fitz.PDF_ENCRYPT_AES_256, owner_pw="owner", user_pw="user")
    document.close()
    with pytest.raises(DocumentError) as exc:
        load_pdf(locked)
    assert "password" in str(exc.value).lower()


def test_markdown_pages_split_on_separators(tmp_path: Path):
    path = tmp_path / "note.md"
    path.write_text(
        "# Test Paper\n\nYear: 2024\nAuthors: X. Author\n\n---\n\n## 2. Methodology\nWe use an LSTM.\n\n---\n\n## 5. Results\nAccuracy 88.0 percent.",
        encoding="utf-8",
    )
    document = load_text_document(path)
    assert document.title == "Test Paper"
    assert document.authors == ["X. Author"]
    assert document.year == 2024
    assert document.page_count == 3
    assert document.logical_pages is True
    assert any("physical page numbers" in warning or "Logical pages" in warning for warning in document.warnings)


def test_empty_document_rejected(tmp_path: Path):
    path = tmp_path / "empty.txt"
    path.write_text("   ", encoding="utf-8")
    with pytest.raises(DocumentError):
        load_text_document(path)


def test_unsupported_extension_rejected(tmp_path: Path):
    path = tmp_path / "notes.docx"
    path.write_bytes(b"data")
    with pytest.raises(DocumentError):
        load_document(path)
