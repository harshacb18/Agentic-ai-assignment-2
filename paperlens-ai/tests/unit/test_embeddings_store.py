"""Embedding determinism and vector-store behaviour."""

from __future__ import annotations

import math

from rag.embeddings import HashingEmbedder, get_embedder


def test_hashing_embedder_is_deterministic_and_normalised():
    embedder = HashingEmbedder()
    first = embedder.embed_documents(["network intrusion detection with LSTM"])[0]
    second = embedder.embed_documents(["network intrusion detection with LSTM"])[0]
    assert first == second
    assert len(first) == embedder.dimension
    assert math.isclose(math.sqrt(sum(value * value for value in first)), 1.0, rel_tol=1e-6)


def test_hashing_embedder_separates_topics():
    embedder = HashingEmbedder()
    vectors = embedder.embed_documents(
        ["convolutional network accuracy on CIC-IDS2017", "autoencoder reconstruction error on NSL-KDD"]
    )
    similarity = sum(a * b for a, b in zip(vectors[0], vectors[1]))
    assert similarity < 0.9


def test_get_embedder_backends():
    embedder, warning = get_embedder("hashing", "any")
    assert embedder.name == "hashing"
    assert warning is None


def test_store_add_query_filter_and_delete(store, manager, fixtures):
    paper_a = fixtures["A"]
    hits = store.query("accuracy CIC-IDS2017 convolutional network", [paper_a], top_k=3, threshold=-1)
    assert hits
    assert all(hit["paper_id"] == paper_a for hit in hits)
    assert hits[0]["page_number"] >= 1
    assert hits[0]["section"] or hits[0]["text"]

    both = store.query("dataset results", [fixtures["A"], fixtures["B"]], top_k=4, threshold=-1)
    assert {hit["paper_id"] for hit in both} <= {fixtures["A"], fixtures["B"]}

    count_before = store.count()
    removed = store.delete_paper(paper_a)
    assert removed > 0
    assert store.count() == count_before - removed
    assert store.query("accuracy", [paper_a], top_k=3, threshold=-1) == []


def test_get_chunk_roundtrip(store, manager, fixtures):
    hits = store.query("results", [fixtures["C"]], top_k=1, threshold=-1)
    chunk = store.get_chunk(hits[0]["chunk_id"])
    assert chunk is not None
    assert chunk["metadata"]["paper_id"] == fixtures["C"]
    assert chunk["text"]
    assert store.get_chunk("does-not-exist") is None
