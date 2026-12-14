"""Chunking: page boundaries, metadata preservation and section detection."""

from __future__ import annotations

from rag.chunker import ChunkerConfig, chunk_document
from rag.pdf_loader import LoadedDocument, PageText, detect_section


def _document(pages: list[str]) -> LoadedDocument:
    return LoadedDocument(
        title="Synthetic chunking paper",
        filename="chunking.md",
        pages=[PageText(page_number=i, text=text) for i, text in enumerate(pages, start=1)],
        page_count=len(pages),
    )


def test_chunks_never_span_pages():
    pages = [
        "1. Introduction\n" + ("intro text about intrusion detection. " * 60),
        "3. Results\n" + ("the model reports an accuracy of 91.2 percent. " * 60),
    ]
    chunks = chunk_document(_document(pages), paper_id="paper-test", config=ChunkerConfig(chunk_size=400, chunk_overlap=50))
    assert chunks
    assert {chunk.page_number for chunk in chunks} == {1, 2}
    for chunk in chunks:
        assert chunk.paper_id == "paper-test"
        assert chunk.paper_title == "Synthetic chunking paper"
        # Page-1 chunks may not contain page-2 text and vice versa.
        if chunk.page_number == 1:
            assert "91.2" not in chunk.text


def test_chunk_metadata_and_unique_ids():
    document = _document(["2. Methodology\n" + ("we train a convolutional network. " * 40)])
    chunks = chunk_document(document, paper_id="paper-abc", config=ChunkerConfig(chunk_size=300, chunk_overlap=40))
    ids = [chunk.chunk_id for chunk in chunks]
    assert len(ids) == len(set(ids))
    assert all(chunk.chunk_id.startswith("paper-abc-p1-") for chunk in chunks)
    assert chunks[0].section == "Methodology"


def test_overlap_must_be_smaller_than_chunk():
    try:
        ChunkerConfig(chunk_size=100, chunk_overlap=100)
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("invalid chunk configuration was accepted")


def test_section_detection_patterns():
    assert detect_section("## 4. Dataset") == "Dataset"
    assert detect_section("3.2 Experimental Setup") == "Experimental Setup"
    assert detect_section("LIMITATIONS") == "Limitations"
    assert detect_section("a normal sentence about results in general") is None


def test_small_trailing_fragment_is_merged_or_dropped():
    document = _document(["Results\n" + ("x" * 500) + "\nok\n"])
    chunks = chunk_document(document, paper_id="paper-frag", config=ChunkerConfig(chunk_size=200, chunk_overlap=20))
    assert all(len(chunk.text) >= 40 for chunk in chunks)
