"""Document lifecycle: validation, deduplication, deletion and re-indexing."""

from __future__ import annotations

from pathlib import Path

import pytest

from rag.document_manager import DocumentManager
from schemas.models import DocumentStatus, PaperKind


def test_ingest_indexes_chunks_and_metadata(manager: DocumentManager, fixtures):
    documents = manager.list_documents()
    assert len(documents) == 4
    first = documents[0]
    assert first.status == DocumentStatus.INDEXED
    assert first.chunk_count > 0
    assert first.kind == PaperKind.SYNTHETIC
    assert first.synthetic_label
    assert manager.store.count() > 0
    assert manager.stats()["indexed"] == 4


def test_duplicate_content_is_detected_by_hash(manager: DocumentManager, fixtures, project_root: Path):
    path = project_root / "data" / "synthetic_fixtures" / "synthetic_study_a.md"
    report = manager.ingest_path(path, kind=PaperKind.SYNTHETIC)
    assert report.error is not None
    assert "Duplicate" in report.error
    assert manager.stats()["papers"] == 4


def test_unsupported_file_type_is_rejected(manager: DocumentManager, tmp_path: Path):
    bad = tmp_path / "data.csv"
    bad.write_text("a,b\n1,2\n", encoding="utf-8")
    report = manager.ingest_path(bad)
    assert report.error
    assert "Unsupported" in report.error


def test_upload_size_limit_enforced(manager: DocumentManager, settings):
    original = settings.max_upload_mb
    settings.max_upload_mb = 0
    try:
        report = manager.ingest_upload(b"%PDF-1.4 fake", "big.pdf")
        assert report.error
    finally:
        settings.max_upload_mb = original


def test_delete_removes_vectors_and_metadata(manager: DocumentManager, fixtures):
    paper_id = fixtures["A"]
    assert manager.store.count_for_paper(paper_id) > 0
    assert manager.delete(paper_id) is True
    assert manager.store.count_for_paper(paper_id) == 0
    assert manager.get(paper_id) is None
    assert fixtures["A"] not in {meta.paper_id for meta in manager.list_documents()}


def test_reindex_recreates_chunks(manager: DocumentManager, fixtures):
    paper_id = fixtures["B"]
    before = manager.get(paper_id).chunk_count
    report = manager.reindex(paper_id)
    assert report.ok
    assert manager.get(paper_id).chunk_count == before


def test_failed_document_is_recorded(manager: DocumentManager, tmp_path: Path):
    broken = tmp_path / "broken.pdf"
    broken.write_bytes(b"%PDF-1.4 broken")
    report = manager.ingest_path(broken)
    assert not report.ok
    stored = [meta for meta in manager.list_documents() if meta.status == DocumentStatus.FAILED]
    assert stored
    assert stored[0].warnings
