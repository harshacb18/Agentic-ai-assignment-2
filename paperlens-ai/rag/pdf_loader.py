"""Document loading for PDF, plain-text and Markdown sources.

PDF text is extracted page by page with PyMuPDF so that every chunk keeps its
physical page number.  Scanned/image-only PDFs, encrypted PDFs and empty files are
reported to the user instead of being silently indexed as empty content.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import fitz  # PyMuPDF

DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+\b")
YEAR_RE = re.compile(r"\b(19\d{2}|20\d{2})\b")
SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".markdown"}

SECTION_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\babstract\b", re.I), "Abstract"),
    (re.compile(r"\b(introduction|motivation)\b", re.I), "Introduction"),
    (re.compile(r"\b(related work|background|literature review|state of the art)\b", re.I), "Related Work"),
    (re.compile(r"\b(methodology|methods?|proposed (method|approach|system|framework|model)|approach|model design|system design|architecture)\b", re.I), "Methodology"),
    (re.compile(r"\b(datasets?|data (collection|description|preprocessing)|corpus)\b", re.I), "Dataset"),
    (re.compile(r"\b(experimental (setup|settings|environment)|implementation details|experiments?)\b", re.I), "Experimental Setup"),
    (re.compile(r"\b(results?|evaluation|performance|findings)\b", re.I), "Results"),
    (re.compile(r"\b(discussion|analysis|comparison)\b", re.I), "Discussion"),
    (re.compile(r"\b(limitations?|threats? to validity|weakness(es)?)\b", re.I), "Limitations"),
    (re.compile(r"\b(conclusions?|future work|summary and outlook)\b", re.I), "Conclusion"),
    (re.compile(r"^\s*(references|bibliography|acknowledg(e)?ments|appendix)\s*$", re.I), "References"),
]

_NUMBERED_HEADING = re.compile(r"^\s*(\d+(\.\d+)*)\.?\s+[A-Z][A-Za-z0-9 ,:/\-()]{2,80}$")
_MARKDOWN_HEADING = re.compile(r"^\s{0,3}(#{1,4})\s+(.{2,90})$")
_PAGE_BREAK = re.compile(r"^\s*---\s*$")


class DocumentError(RuntimeError):
    """Raised when a document cannot be processed at all."""


@dataclass
class PageText:
    page_number: int
    text: str
    printed_label: str | None = None


@dataclass
class LoadedDocument:
    title: str
    filename: str
    pages: list[PageText]
    authors: list[str] = field(default_factory=list)
    year: int | None = None
    doi: str | None = None
    source_url: str | None = None
    license: str | None = None
    page_count: int = 0
    warnings: list[str] = field(default_factory=list)
    logical_pages: bool = False


def _clean(text: str) -> str:
    text = text.replace("\u00ad", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def detect_section(line: str) -> str | None:
    """Return a canonical section name when *line* looks like a section heading."""
    candidate = line.strip().strip("#").strip()
    if not candidate or len(candidate) > 90:
        return None
    md = _MARKDOWN_HEADING.match(line)
    numbered = _NUMBERED_HEADING.match(candidate)
    looks_like_heading = bool(md or numbered) or candidate.isupper()
    short_label = len(candidate) <= 28 and candidate.count(" ") <= 3
    for pattern, name in SECTION_PATTERNS:
        if pattern.search(candidate):
            # Section names are short labels or headings; a full sentence that merely
            # mentions "results" must not open a new section.
            if looks_like_heading or short_label:
                return name
    return None


def _authors_from_metadata(raw: str | None) -> list[str]:
    if not raw:
        return []
    raw = raw.strip()
    if not raw:
        return []
    if ";" in raw:
        parts = raw.split(";")
    elif " and " in raw:
        parts = re.split(r"\s+and\s+", raw)
    else:
        parts = raw.split(",")
    authors = [p.strip() for p in parts if p.strip() and len(p.strip()) < 120]
    return authors[:12]


def _year_from_pdf_metadata(meta: dict) -> int | None:
    for key in ("creationDate", "modDate"):
        value = meta.get(key) or ""
        match = re.search(r"(19\d{2}|20\d{2})", str(value))
        if match:
            year = int(match.group(1))
            if 1900 <= year <= 2100:
                return year
    return None


def _detect_doi(text: str) -> str | None:
    match = DOI_RE.search(text)
    return match.group(0).rstrip(".,;)") if match else None


def _guess_title(page1: str, fallback: str) -> tuple[str, list[str]]:
    lines = [ln.strip() for ln in page1.splitlines() if ln.strip()]
    for line in lines[:15]:
        if 15 <= len(line) <= 220 and not line.lower().startswith(("arxiv:", "doi", "http")):
            following = lines[lines.index(line) + 1] if lines.index(line) + 1 < len(lines) else ""
            # A title is usually followed by an author line or an affiliation/abstract.
            if len(following) < 250:
                return line, []
    return fallback, []


def load_pdf(path: Path, ocr_threshold: int = 80) -> LoadedDocument:
    try:
        handle = fitz.open(path)
    except Exception as exc:  # pragma: no cover - depends on corrupt fixtures
        raise DocumentError(f"Could not open PDF (corrupted or unsupported): {exc}") from exc

    try:
        if handle.needs_pass or handle.is_encrypted:
            raise DocumentError(
                "PDF is password protected. PaperLens AI does not attempt to break encryption; "
                "please provide an unprotected copy."
            )
        if handle.page_count == 0:
            raise DocumentError("PDF contains no pages.")

        pages: list[PageText] = []
        for index in range(handle.page_count):
            page = handle.load_page(index)
            try:
                text = _clean(page.get_text("text"))
            except Exception:
                text = ""
            label = None
            try:
                label = page.get_label() or None
            except Exception:
                label = None
            pages.append(PageText(page_number=index + 1, text=text, printed_label=label))

        meta = handle.metadata or {}
        first_text = pages[0].text if pages else ""
        fallback_title = path.stem
        title = (meta.get("title") or "").strip()
        authors = _authors_from_metadata(meta.get("author"))
        if not title or len(title) < 8:
            guessed, _ = _guess_title(first_text, fallback_title)
            title = guessed
        year = _year_from_pdf_metadata(meta)
        doi = _detect_doi(first_text)
        total_chars = sum(len(p.text) for p in pages)
        warnings: list[str] = []
        if total_chars < ocr_threshold * max(1, handle.page_count):
            warnings.append(
                "This PDF appears to be scanned or image-only (almost no extractable text). "
                "OCR is not bundled with PaperLens AI, so it was not indexed for retrieval. "
                "Upload a text-based PDF or run OCR externally first."
            )
        if total_chars == 0:
            raise DocumentError(
                "No extractable text found in PDF. It is probably a scanned document; "
                "OCR support is not available in this deployment."
            )
        # Author and year fields stay empty when the PDF metadata does not carry them; the
        # source manifest (data/sources.json) can supply them later. No warning is raised
        # here because missing metadata is reported through the fields themselves.
        return LoadedDocument(
            title=title[:250],
            filename=path.name,
            pages=pages,
            authors=authors,
            year=year,
            doi=doi,
            page_count=len(pages),
            warnings=warnings,
        )
    finally:
        handle.close()


def load_text_document(path: Path) -> LoadedDocument:
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise DocumentError(f"Could not read text document: {exc}") from exc
    if not raw.strip():
        raise DocumentError("Document is empty.")

    lines = raw.splitlines()
    title = path.stem
    for line in lines[:10]:
        if line.strip().startswith("#"):
            title = line.strip().lstrip("#").strip() or title
            break

    # Explicit page breaks ("---" on their own line) become logical pages so that
    # synthetic fixtures can demonstrate page-level citations reproducibly.
    segments: list[str] = []
    buffer: list[str] = []
    for line in lines:
        if _PAGE_BREAK.match(line):
            segments.append("\n".join(buffer).strip())
            buffer = []
        else:
            buffer.append(line)
    segments.append("\n".join(buffer).strip())

    logical_pages = len(segments) > 1
    if not logical_pages:
        segments = [raw]

    pages: list[PageText] = []
    for index, segment in enumerate(segments, start=1):
        pages.append(PageText(page_number=index, text=_clean(segment), printed_label=None))

    warnings: list[str] = []
    if not logical_pages:
        warnings.append(
            "This document has no physical page numbers; citations use section names and chunk identifiers."
        )
    else:
        warnings.append(
            "Logical pages were derived from '---' page breaks in the source text (no physical PDF pages)."
        )

    doi = _detect_doi(raw[:4000])
    year = None
    meta_header = "\n".join(lines[:12])
    year_match = re.search(r"(?:year|published|date)\s*[:\-]?\s*((?:19|20)\d{2})", meta_header, re.I)
    if year_match:
        year = int(year_match.group(1))
    authors: list[str] = []
    author_match = re.search(r"^(?:authors?)\s*[:\-]\s*(.+)$", meta_header, re.I | re.M)
    if author_match:
        authors = _authors_from_metadata(author_match.group(1))
    return LoadedDocument(
        title=title[:250],
        filename=path.name,
        pages=pages,
        authors=authors,
        year=year,
        doi=doi,
        page_count=len(pages),
        warnings=warnings,
        logical_pages=logical_pages,
    )


def load_document(path: Path, ocr_threshold: int = 80) -> LoadedDocument:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise DocumentError(f"Unsupported file type '{suffix}'. Supported: PDF, TXT, Markdown.")
    if not path.exists():
        raise DocumentError(f"File not found: {path.name}")
    if path.stat().st_size == 0:
        raise DocumentError("File is empty (0 bytes).")
    if suffix == ".pdf":
        return load_pdf(path, ocr_threshold=ocr_threshold)
    return load_text_document(path)
