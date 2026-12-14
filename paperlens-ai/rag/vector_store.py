"""Persistent ChromaDB vector store for research-paper chunks."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings

from rag.embeddings import BaseEmbedder
from schemas.models import Chunk, DocumentMeta, PaperKind


def collection_name_for(embedder_name: str, model: str, chunk_size: int, chunk_overlap: int) -> str:
    raw = f"{embedder_name}|{model}|{chunk_size}|{chunk_overlap}"
    digest = hashlib.blake2b(raw.encode("utf-8"), digest_size=6).hexdigest()
    return f"chunks_{digest}"


def _sanitise_metadata(value: Any) -> str | int | float | bool:
    if value is None:
        return ""
    if isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


class VectorStore:
    """Thin, testable wrapper around a persistent Chroma collection."""

    def __init__(
        self,
        embedder: BaseEmbedder,
        persist_dir: Path,
        collection_name: str,
    ) -> None:
        self.embedder = embedder
        self.collection_name = collection_name
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(
            path=str(persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False, allow_reset=True),
        )
        self._collection = self._client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine", "embedder": embedder.name},
        )

    # ------------------------------------------------------------------ writes
    def add_chunks(self, chunks: list[Chunk], metas: dict[str, DocumentMeta]) -> int:
        if not chunks:
            return 0
        documents = [chunk.text for chunk in chunks]
        embeddings = self.embedder.embed_documents(documents)
        ids = [chunk.chunk_id for chunk in chunks]
        metadatas = []
        for chunk in chunks:
            meta = metas.get(chunk.paper_id)
            metadatas.append(
                {
                    "chunk_id": chunk.chunk_id,
                    "paper_id": chunk.paper_id,
                    "paper_title": chunk.paper_title,
                    "filename": meta.filename if meta else "",
                    "authors": ", ".join(meta.authors) if meta and meta.authors else "",
                    "year": int(meta.year) if meta and meta.year else 0,
                    "page_number": int(chunk.page_number),
                    "printed_page_label": _sanitise_metadata(chunk.printed_page_label),
                    "section": _sanitise_metadata(chunk.section),
                    "order_index": int(chunk.order_index),
                    "kind": (meta.kind.value if meta else PaperKind.USER.value),
                }
            )
        # Upsert keeps re-indexing idempotent.
        self._collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)
        return len(chunks)

    def delete_paper(self, paper_id: str) -> int:
        existing = self._collection.get(where={"paper_id": {"$eq": paper_id}}, include=[])
        count = len(existing.get("ids", []))
        if count:
            self._collection.delete(where={"paper_id": {"$eq": paper_id}})
        return count

    def reset(self) -> None:
        ids = self._collection.get(include=[]).get("ids", [])
        if ids:
            self._collection.delete(ids=ids)

    # ------------------------------------------------------------------- reads
    def count(self) -> int:
        return int(self._collection.count())

    def count_for_paper(self, paper_id: str) -> int:
        try:
            return len(self._collection.get(where={"paper_id": {"$eq": paper_id}}, include=[]).get("ids", []))
        except Exception:
            return 0

    def indexed_paper_ids(self) -> set[str]:
        try:
            result = self._collection.get(include=["metadatas"], limit=100000)
        except Exception:
            return set()
        return {meta.get("paper_id") for meta in result.get("metadatas", []) if meta}

    def query(
        self,
        text: str,
        paper_ids: list[str] | None = None,
        top_k: int = 6,
        threshold: float = 0.0,
    ) -> list[dict[str, Any]]:
        if self.count() == 0:
            return []
        where: dict[str, Any] | None = None
        if paper_ids:
            where = {"paper_id": {"$in": list(paper_ids)}} if len(paper_ids) > 1 else {"paper_id": {"$eq": paper_ids[0]}}
        embedding = self.embedder.embed_query(text)
        try:
            result = self._collection.query(
                query_embeddings=[embedding],
                n_results=max(1, min(top_k, max(1, self.count()))),
                where=where,
                include=["documents", "metadatas", "distances"],
            )
        except Exception:
            return []
        hits: list[dict[str, Any]] = []
        documents = (result.get("documents") or [[]])[0]
        metadatas = (result.get("metadatas") or [[]])[0]
        distances = (result.get("distances") or [[]])[0]
        for document, metadata, distance in zip(documents, metadatas, distances):
            score = 1.0 - float(distance)
            if score < threshold:
                continue
            hits.append(
                {
                    "chunk_id": metadata.get("chunk_id", ""),
                    "paper_id": metadata.get("paper_id", ""),
                    "paper_title": metadata.get("paper_title", ""),
                    "filename": metadata.get("filename", ""),
                    "authors": metadata.get("authors", ""),
                    "year": int(metadata.get("year") or 0) or None,
                    "page_number": int(metadata.get("page_number") or 0),
                    "printed_page_label": metadata.get("printed_page_label") or None,
                    "section": metadata.get("section") or None,
                    "kind": metadata.get("kind", PaperKind.USER.value),
                    "text": document,
                    "score": score,
                }
            )
        return hits

    def get_chunk(self, chunk_id: str) -> dict[str, Any] | None:
        try:
            result = self._collection.get(ids=[chunk_id], include=["documents", "metadatas"])
        except Exception:
            return None
        ids = result.get("ids") or []
        if not ids:
            return None
        metadata = (result.get("metadatas") or [{}])[0]
        document = (result.get("documents") or [""])[0]
        return {"chunk_id": chunk_id, "metadata": metadata, "text": document}
