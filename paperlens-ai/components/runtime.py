"""Streamlit runtime helpers: cached services and session state."""

from __future__ import annotations

import uuid
from typing import Any

import streamlit as st

from config.settings import Settings, get_settings
from rag.document_manager import DocumentManager
from services.llm_provider import provider_health
from services.persistence import Repository
from workflows.research_graph import ResearchWorkflow


@st.cache_resource(show_spinner=False)
def _repository(_key: str) -> Repository:
    return Repository()


def repository() -> Repository:
    return _repository(str(get_settings().embedding_key))


def _manager_signature(settings: Settings) -> str:
    return f"{settings.embedding_backend}|{settings.embedding_model}|{settings.chunk_size}|{settings.chunk_overlap}"


@st.cache_resource(show_spinner=False)
def _manager(_signature: str) -> DocumentManager:
    return DocumentManager(settings=get_settings(), repository=repository())


def manager() -> DocumentManager:
    return _manager(_manager_signature(get_settings()))


@st.cache_resource(show_spinner=False)
def _workflow(signature: str) -> ResearchWorkflow:
    return ResearchWorkflow(settings=get_settings(), manager=manager(), repository=repository())


def workflow() -> ResearchWorkflow:
    settings = get_settings()
    signature = (
        f"{settings.llm_provider}|{settings.llm_model}|{settings.max_revisions}|"
        f"{settings.max_retrieval_attempts}|{_manager_signature(settings)}"
    )
    return _workflow(signature)


def refresh_services() -> None:
    """Clear cached services after a settings change or a library mutation."""
    st.cache_resource.clear()


def session_id() -> str:
    if "paperlens_session" not in st.session_state:
        st.session_state["paperlens_session"] = f"session-{uuid.uuid4().hex[:8]}"
    return st.session_state["paperlens_session"]


def llm_health(force: bool = False) -> dict[str, Any]:
    cache_key = "llm_health"
    settings = get_settings()
    signature = f"{settings.llm_provider}|{settings.llm_model}|{bool(settings.api_key())}"
    cached = st.session_state.get(cache_key)
    if cached and cached.get("signature") == signature and not force:
        return cached["value"]
    value = provider_health(settings)
    st.session_state[cache_key] = {"signature": signature, "value": value}
    return value


def store_run(state: dict[str, Any]) -> None:
    st.session_state["last_run_id"] = state.get("run_id")
    history = st.session_state.setdefault("run_history", [])
    history.insert(0, state.get("run_id"))
    st.session_state["run_history"] = list(dict.fromkeys(history))[:20]


def available_runs(limit: int = 40) -> list[dict[str, Any]]:
    return repository().list_runs(limit=limit)


def selected_run_id(key: str = "run_selector") -> str | None:
    runs = available_runs()
    if not runs:
        return None
    option_ids = [run["run_id"] for run in runs]
    label_map = {
        run["run_id"]: f"{run['created_at'][:19]} · {run['query'][:60]} · {run['status']}"
        for run in runs
    }
    preferred = st.session_state.get("last_run_id")
    default_index = option_ids.index(preferred) if preferred in option_ids else 0
    return st.selectbox(
        "Research run",
        options=option_ids,
        index=default_index,
        format_func=lambda value: label_map.get(value, value),
        key=key,
    )
