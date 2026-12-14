"""Document lifecycle: validation, deduplication, ingestion, indexing and deletion."""

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from config.settings import (
    CHROMA_DIR,
    SAMPLE_DIR,
    SYNTHETIC_DIR,
    UPLOAD_DIR,
    Settings,
    get_settings,
)
from rag.chunker import ChunkerConfig, chunk_document
from rag.embeddings import get_embedder
from rag.pdf_loader import DocumentError, LoadedDocument, load_document
from rag.vector_store import VectorStore, collection_name_for
from schemas.models import Chunk, DocumentMeta, DocumentStatus, PaperKind, utc_now
from services.persistence import Repository
from services.security import ensure_inside, redact_secrets, sanitize_filename, validate_upload


class DuplicateDocument(RuntimeError):
    def __init__(self, existing: DocumentMeta) -> None:
        super().__init__(f"Already indexed as '{existing.title}' ({existing.paper_id}).")
        self.existing = existing


@dataclass
class IngestReport:
    meta: DocumentMeta | None = None
    chunks: list[Chunk] = field(default_factory=list)
    error: str | None = None
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.meta is not None and self.meta.status == DocumentStatus.INDEXED


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


class DocumentManager:
    """Single entry point for everything that touches the paper library."""

    def __init__(
        self,
        settings: Settings | None = None,
        repository: Repository | None = None,
        store: VectorStore | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.repo = repository or Repository()
        if store is None:
            embedder, warning = get_embedder(self.settings.embedding_backend, self.settings.embedding_model)
            self.embedder_warning = warning
            store = VectorStore(
                embedder=embedder,
                persist_dir=CHROMA_DIR,
                collection_name=collection_name_for(
                    embedder.name,
                    self.settings.embedding_model,
                    self.settings.chunk_size,
                    self.settings.chunk_overlap,
                ),
            )
        else:
            self.embedder_warning = None
        self.store = store

    # ------------------------------------------------------------------ helpers
    def _source_manifest(self) -> dict[str, Any]:
        for candidate in (SAMPLE_DIR.parent / "sources.json", SAMPLE_DIR / "sources.json"):
            if candidate.exists():
                path = candidate
                break
        else:
            return {}
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        entries = raw.get("papers", raw) if isinstance(raw, dict) else raw
        manifest: dict[str, Any] = {}
        if isinstance(entries, list):
            for entry in entries:
                if isinstance(entry, dict) and entry.get("local_filename"):
                    manifest[entry["local_filename"]] = entry
        elif isinstance(entries, dict):
            manifest = {key: value for key, value in entries.items() if isinstance(value, dict)}
        return manifest

    def _apply_manifest_metadata(self, document: LoadedDocument, filename: str) -> LoadedDocument:
        entry = self._source_manifest().get(filename)
        if not entry:
            return document
        title = entry.get("title") or document.title
        authors = entry.get("authors") or document.authors
        if isinstance(authors, str):
            authors = [a.strip() for a in authors.split(";") if a.strip()]
        year = entry.get("year") or document.year
        return replace(
            document,
            title=title,
            authors=list(authors),
            year=int(year) if year else None,
            doi=entry.get("doi") or document.doi,
            source_url=entry.get("source_url") or document.source_url,
            license=entry.get("license") or document.license,
        )

    # ------------------------------------------------------------------ ingest
    def ingest_path(
        self,
        path: Path,
        kind: PaperKind = PaperKind.USER,
        synthetic_label: str | None = None,
        copy_into_library: bool = True,
        display_title: str | None = None,
    ) -> IngestReport:
        path = Path(path)
        safe_name, problems = validate_upload(path.name, path.stat().st_size if path.exists() else 0, self.settings.max_upload_mb)
        if problems:
            return IngestReport(error="; ".join(problems))

        sha = _sha256(path)
        existing = next((paper for paper in self.repo.list_papers() if paper.sha256 == sha), None)
        if existing:
            return IngestReport(
                meta=existing,
                error=f"Duplicate document: identical content is already indexed as '{existing.title}'.",
                warnings=["Duplicate detected via SHA-256 file hash; the existing entry was kept."],
            )

        try:
            document = load_document(path, ocr_threshold=self.settings.ocr_warning_threshold)
        except DocumentError as exc:
            meta = self._failed_meta(path, safe_name, sha, kind, str(exc), synthetic_label)
            self.repo.save_paper(meta)
            return IngestReport(meta=meta, error=str(exc))

        document = self._apply_manifest_metadata(document, path.name)
        if display_title:
            document.title = display_title

        paper_id = f"paper-{sha[:12]}"
        config = ChunkerConfig(chunk_size=self.settings.chunk_size, chunk_overlap=self.settings.chunk_overlap)
        chunks = chunk_document(document, paper_id=paper_id, config=config)
        if not chunks:
            meta = self._failed_meta(path, safe_name, sha, kind, "No indexable text chunks were produced.", synthetic_label)
            self.repo.save_paper(meta)
            return IngestReport(meta=meta, error="No indexable text chunks were produced.")

        stored_filename = safe_name
        if copy_into_library:
            target = ensure_inside(UPLOAD_DIR, UPLOAD_DIR / f"{paper_id}{Path(safe_name).suffix}")
            if Path(path).resolve() != target.resolve():
                shutil.copy2(path, target)
            stored_filename = target.name

        meta = DocumentMeta(
            paper_id=paper_id,
            title=document.title,
            filename=stored_filename,
            authors=document.authors,
            year=document.year,
            doi=document.doi,
            source_url=document.source_url,
            license=document.license,
            sha256=sha,
            page_count=document.page_count,
            chunk_count=len(chunks),
            kind=kind,
            status=DocumentStatus.INDEXED,
            added_at=utc_now(),
            warnings=list(document.warnings),
            synthetic_label=synthetic_label,
            embedding_key=self.settings.embedding_key,
        )
        if self.embedder_warning:
            meta.warnings.append(self.embedder_warning)
        try:
            self.store.add_chunks(chunks, {meta.paper_id: meta})
        except Exception as exc:  # pragma: no cover - storage failures
            meta.status = DocumentStatus.FAILED
            meta.warnings.append(f"Vector indexing failed: {redact_secrets(str(exc))}")
            self.repo.save_paper(meta)
            return IngestReport(meta=meta, error=meta.warnings[-1])
        self.repo.save_paper(meta)
        return IngestReport(meta=meta, chunks=chunks, warnings=meta.warnings)

    def ingest_upload(self, data: bytes, filename: str, kind: PaperKind = PaperKind.USER) -> IngestReport:
        safe_name, problems = validate_upload(filename, len(data), self.settings.max_upload_mb)
        if problems:
            return IngestReport(error="; ".join(problems))
        temp_dir = UPLOAD_DIR / "_staging"
        temp_dir.mkdir(parents=True, exist_ok=True)
        temp_path = ensure_inside(temp_dir, temp_dir / safe_name)
        temp_path.write_bytes(data)
        try:
            return self.ingest_path(temp_path, kind=kind)
        finally:
            temp_path.unlink(missing_ok=True)

    def _failed_meta(
        self,
        path: Path,
        safe_name: str,
        sha: str,
        kind: PaperKind,
        error: str,
        synthetic_label: str | None,
    ) -> DocumentMeta:
        return DocumentMeta(
            paper_id=f"paper-{sha[:12]}",
            title=path.stem,
            filename=safe_name,
            sha256=sha,
            kind=kind,
            status=DocumentStatus.FAILED,
            added_at=utc_now(),
            warnings=[redact_secrets(error)],
            synthetic_label=synthetic_label,
        )

    # ------------------------------------------------------------------- query
    def list_documents(self) -> list[DocumentMeta]:
        return self.repo.list_papers()

    def get(self, paper_id: str) -> DocumentMeta | None:
        return self.repo.get_paper(paper_id)

    def paper_map(self) -> dict[str, DocumentMeta]:
        return {paper.paper_id: paper for paper in self.repo.list_papers()}

    def lookup(self, paper_ids: list[str]) -> dict[str, DocumentMeta]:
        return {paper_id: paper for paper_id, paper in self.paper_map().items() if paper_id in paper_ids}

    # ------------------------------------------------------------------ delete
    def delete(self, paper_id: str) -> bool:
        meta = self.repo.get_paper(paper_id)
        if not meta:
            return False
        self.store.delete_paper(paper_id)
        stored = UPLOAD_DIR / meta.filename
        if stored.exists():
            stored.unlink(missing_ok=True)
        self.repo.delete_paper(paper_id)
        return True

    def reindex(self, paper_id: str) -> IngestReport:
        meta = self.repo.get_paper(paper_id)
        if not meta:
            return IngestReport(error="Paper not found.")
        candidate = UPLOAD_DIR / meta.filename
        if not candidate.exists():
            for directory in (SAMPLE_DIR, SYNTHETIC_DIR):
                alternative = directory / meta.filename
                if alternative.exists():
                    candidate = alternative
                    break
        if not candidate.exists():
            return IngestReport(error=f"Original file '{meta.filename}' is no longer available for re-indexing.")
        self.store.delete_paper(paper_id)
        self.repo.delete_paper(paper_id)
        return self.ingest_path(candidate, kind=meta.kind, synthetic_label=meta.synthetic_label)

    def reindex_all(self) -> list[IngestReport]:
        reports = []
        for meta in self.list_documents():
            reports.append(self.reindex(meta.paper_id))
        return reports

    # -------------------------------------------------------------- statistics
    def stats(self) -> dict[str, Any]:
        papers = self.list_documents()
        stale = sum(
            1
            for paper in papers
            if paper.status == DocumentStatus.INDEXED
            and paper.chunk_count > 0
            and self.store.count_for_paper(paper.paper_id) == 0
        )
        return {
            "papers": len(papers),
            "indexed": sum(1 for p in papers if p.status == DocumentStatus.INDEXED),
            "failed": sum(1 for p in papers if p.status == DocumentStatus.FAILED),
            "chunks": self.store.count(),
            "genuine": sum(1 for p in papers if p.kind == PaperKind.GENUINE),
            "synthetic": sum(1 for p in papers if p.kind == PaperKind.SYNTHETIC),
            "user_upload": sum(1 for p in papers if p.kind == PaperKind.USER),
            "embedder": self.store.embedder.name,
            "embedding_warning": self.embedder_warning,
            "stale": stale,
        }

    # ----------------------------------------------------------------- samples
    def load_samples(self) -> list[IngestReport]:
        reports: list[IngestReport] = []
        for directory, kind in ((SAMPLE_DIR, PaperKind.GENUINE), (SYNTHETIC_DIR, PaperKind.SYNTHETIC)):
            if not directory.exists():
                continue
            for path in sorted(directory.iterdir()):
                if path.suffix.lower() not in {".pdf", ".txt", ".md"}:
                    continue
                label = None
                if kind == PaperKind.SYNTHETIC:
                    label = "CONTROLLED SYNTHETIC FIXTURE — not published research"
                try:
                    reports.append(self.ingest_path(path, kind=kind, synthetic_label=label))
                except Exception as exc:  # pragma: no cover - defensive
                    reports.append(IngestReport(error=f"{path.name}: {redact_secrets(str(exc))}"))
        return reports

    def preview(self, paper_id: str, max_chars: int = 4000) -> str:
        hits = self.store.query(
            "research objective methodology results", [paper_id], top_k=6, threshold=-1.0
        )
        if not hits:
            return "No indexed passages available for preview."
        hits.sort(key=lambda item: (item["page_number"], item["chunk_id"]))
        parts = []
        for hit in hits:
            header = f"— page {hit['page_number']}" + (f" · {hit['section']}" if hit.get("section") else "")
            parts.append(f"{header}\n{hit['text']}")
        return "\n\n".join(parts)[:max_chars]
