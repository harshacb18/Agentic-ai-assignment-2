"""Embedding backends.

Default behaviour is local Sentence-Transformer inference (``all-MiniLM-L6-v2``).
A deterministic hashing embedder is available as an offline/no-download fallback so
that tests, air-gapped demos and CI never depend on a model download.  The active
backend is always reported to the UI and stored with the collection name, so vectors
from different backends can never be mixed.
"""

from __future__ import annotations

import hashlib
import math
import re
from functools import lru_cache
from typing import Iterable

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9\-_]+")


class EmbeddingBackendUnavailable(RuntimeError):
    pass


class BaseEmbedder:
    name: str = "base"
    dimension: int = 384

    def embed_documents(self, texts: Iterable[str]) -> list[list[float]]:  # pragma: no cover - interface
        raise NotImplementedError

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]


class HashingEmbedder(BaseEmbedder):
    """Deterministic hashed bag-of-words embedder (no downloads, fully offline)."""

    name = "hashing"
    dimension = 384

    def _vector(self, text: str) -> list[float]:
        vector = [0.0] * self.dimension
        tokens = _TOKEN_RE.findall(text.lower())
        if not tokens:
            return vector
        grams = list(tokens)
        grams.extend(f"{a}_{b}" for a, b in zip(tokens, tokens[1:]))
        for gram in grams:
            digest = hashlib.blake2b(gram.encode("utf-8"), digest_size=8).digest()
            bucket = int.from_bytes(digest[:4], "big") % self.dimension
            sign = 1.0 if digest[4] % 2 else -1.0
            vector[bucket] += sign
        norm = math.sqrt(sum(value * value for value in vector))
        if norm:
            vector = [value / norm for value in vector]
        return vector

    def embed_documents(self, texts: Iterable[str]) -> list[list[float]]:
        return [self._vector(text) for text in texts]


class SentenceTransformerEmbedder(BaseEmbedder):
    name = "sentence-transformers"

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        clean = model_name.split("/")[-1]
        try:
            from sentence_transformers import SentenceTransformer
        except Exception as exc:  # pragma: no cover - depends on install
            raise EmbeddingBackendUnavailable(f"sentence-transformers not importable: {exc}") from exc
        try:
            self._model = SentenceTransformer(clean)
        except Exception as exc:  # pragma: no cover - depends on download/network
            raise EmbeddingBackendUnavailable(f"Could not load embedding model '{clean}': {exc}") from exc
        self.model_name = clean
        self.dimension = int(self._model.get_sentence_embedding_dimension())

    def embed_documents(self, texts: Iterable[str]) -> list[list[float]]:
        values = list(texts)
        if not values:
            return []
        vectors = self._model.encode(
            values, normalize_embeddings=True, batch_size=32, show_progress_bar=False
        )
        return [list(map(float, row)) for row in vectors]


@lru_cache(maxsize=8)
def _build_embedder(backend: str, model: str) -> tuple[BaseEmbedder, str | None]:
    """Return (embedder, warning).  Falls back to hashing when requested."""
    backend = (backend or "auto").lower()
    if backend in {"hash", "hashing", "offline"}:
        return HashingEmbedder(), None
    if backend in {"auto", "sentence-transformers", "st"}:
        try:
            embedder = SentenceTransformerEmbedder(model)
            return embedder, None
        except EmbeddingBackendUnavailable as exc:
            if backend == "auto":
                return HashingEmbedder(), (
                    f"Sentence-Transformers embeddings unavailable ({exc}); "
                    "fell back to the deterministic hashing embedder. Retrieval quality is reduced "
                    "but the workflow remains fully functional offline."
                )
            raise
    raise ValueError(f"Unknown embedding backend '{backend}'. Use auto, sentence-transformers or hashing.")


def get_embedder(backend: str = "auto", model: str = "all-MiniLM-L6-v2") -> tuple[BaseEmbedder, str | None]:
    return _build_embedder(backend, model)


def clear_embedder_cache() -> None:
    _build_embedder.cache_clear()
