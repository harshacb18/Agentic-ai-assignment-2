"""Shared pytest fixtures.

Environment variables are set *before* importing the application config so tests use an
isolated data directory, the deterministic offline LLM engine and the hashing embedder
(no model download, no network, no paid API calls).
"""

from __future__ import annotations

import os
import sys
import tempfile
import uuid
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

TEST_ROOT = Path(tempfile.mkdtemp(prefix="paperlens-test-"))
os.environ.setdefault("DATA_DIR", str(TEST_ROOT / "data"))
os.environ.setdefault("CHROMA_DIR", str(TEST_ROOT / "data" / "chroma"))
os.environ.setdefault("UPLOAD_DIR", str(TEST_ROOT / "data" / "uploads"))
os.environ.setdefault("PAPERLENS_DB", str(TEST_ROOT / "data" / "test.db"))
os.environ["EMBEDDING_BACKEND"] = "hashing"
os.environ["LLM_PROVIDER"] = "mock"
os.environ["RELEVANCE_THRESHOLD"] = "0.0"
os.environ["MAX_REVISIONS"] = "3"
os.environ["MAX_RETRIEVAL_ATTEMPTS"] = "3"

from config.settings import SYNTHETIC_DIR, Settings, get_settings  # noqa: E402
from rag.document_manager import DocumentManager  # noqa: E402
from rag.embeddings import get_embedder  # noqa: E402
from rag.vector_store import VectorStore  # noqa: E402
from schemas.models import PaperKind  # noqa: E402
from services.llm_provider import MockProvider  # noqa: E402
from services.persistence import Repository  # noqa: E402
from workflows.research_graph import ResearchWorkflow  # noqa: E402

FIXTURE_FILES = {
    "A": SYNTHETIC_DIR / "synthetic_study_a.md",
    "B": SYNTHETIC_DIR / "synthetic_study_b.md",
    "C": SYNTHETIC_DIR / "synthetic_study_c.md",
    "D": SYNTHETIC_DIR / "synthetic_study_d.md",
}


@pytest.fixture
def settings() -> Settings:
    return Settings(
        llm_provider="mock",
        embedding_backend="hashing",
        chunk_size=900,
        chunk_overlap=150,
        relevance_threshold=0.0,
        max_revisions=3,
        max_retrieval_attempts=3,
        top_k=5,
        per_paper_k=4,
    )


@pytest.fixture
def repo(tmp_path: Path) -> Repository:
    return Repository(db_path=tmp_path / "paperlens-test.db")


@pytest.fixture
def store(settings: Settings) -> VectorStore:
    embedder, _ = get_embedder("hashing", "test")
    return VectorStore(
        embedder=embedder,
        persist_dir=Path(os.environ["CHROMA_DIR"]),
        collection_name=f"test_{uuid.uuid4().hex[:10]}",
    )


@pytest.fixture
def manager(settings: Settings, repo: Repository, store: VectorStore) -> DocumentManager:
    return DocumentManager(settings=settings, repository=repo, store=store)


@pytest.fixture
def fixtures(manager: DocumentManager) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for letter, path in FIXTURE_FILES.items():
        report = manager.ingest_path(
            path, kind=PaperKind.SYNTHETIC, synthetic_label="CONTROLLED SYNTHETIC FIXTURE"
        )
        assert report.ok, report.error
        mapping[letter] = report.meta.paper_id
    return mapping


@pytest.fixture
def workflow(settings: Settings, manager: DocumentManager, repo: Repository) -> ResearchWorkflow:
    return ResearchWorkflow(
        settings=settings, manager=manager, repository=repo, provider=MockProvider(settings)
    )


@pytest.fixture(scope="session")
def project_root() -> Path:
    return PROJECT_ROOT


def make_workflow(settings: Settings, manager: DocumentManager, repo: Repository) -> ResearchWorkflow:
    return ResearchWorkflow(
        settings=settings, manager=manager, repository=repo, provider=MockProvider(settings)
    )
