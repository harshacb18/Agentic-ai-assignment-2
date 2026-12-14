"""Settings: provider, retrieval, chunking and loop limits (no secrets stored)."""

from __future__ import annotations

import streamlit as st

from components.runtime import llm_health, refresh_services
from components.ui import page_header
from config.settings import (
    PERSISTABLE_FIELDS,
    PROVIDERS,
    SUGGESTED_MODELS,
    get_settings,
    reset_settings,
    save_settings,
)
from services.llm_provider import provider_health

page_header("Settings", "LLM provider, retrieval, chunking and workflow limits. Secrets stay in environment variables.")

settings = get_settings()
health = llm_health()

st.subheader("LLM provider")
st.caption(
    "API keys are read from environment variables (`.env` or the container environment) and are never stored, "
    "displayed or logged by the application."
)
with st.form("provider-form"):
    provider = st.selectbox(
        "Provider",
        options=list(PROVIDERS),
        index=list(PROVIDERS).index(settings.llm_provider) if settings.llm_provider in PROVIDERS else 0,
        help="mock = deterministic offline engine (no network). ollama = local inference.",
    )
    suggested = SUGGESTED_MODELS.get(provider, [])
    model = st.text_input(
        "Model name",
        value=settings.llm_model if settings.llm_provider == provider else (suggested[0] if suggested else ""),
        help="Any model supported by the provider. Defaults: " + ", ".join(suggested),
    )
    temperature = st.slider("Temperature", 0.0, 1.0, float(settings.temperature), 0.05)
    timeout_seconds = st.number_input("Request timeout (seconds)", 10, 300, int(settings.timeout_seconds))
    max_retries = st.number_input("Structured-output retries", 0, 5, int(settings.max_retries))
    allow_external = st.checkbox(
        "Allow sending retrieved passages to a hosted provider",
        value=bool(settings.allow_external_llm),
        help="When unchecked, a hosted provider is refused at runtime; use mock or Ollama for local-only inference.",
    )
    save_provider = st.form_submit_button("Save provider settings", type="primary")

if save_provider:
    save_settings(
        {
            "llm_provider": provider,
            "llm_model": model.strip(),
            "temperature": temperature,
            "timeout_seconds": int(timeout_seconds),
            "max_retries": int(max_retries),
            "allow_external_llm": bool(allow_external),
        }
    )
    refresh_services()
    st.success("Provider settings saved.")
    st.rerun()

environment_keys = {
    "gemini": "GEMINI_API_KEY (or GOOGLE_API_KEY)",
    "groq": "GROQ_API_KEY",
    "openai": "OPENAI_API_KEY (or LLM_API_KEY) + optional OPENAI_BASE_URL",
    "ollama": "OLLAMA_BASE_URL (default http://127.0.0.1:11434) — no key required",
    "mock": "none — runs fully offline",
}
st.markdown(
    f"**Active:** `{health.get('provider')}` · model `{health.get('model')}` · "
    f"key configured: {'yes' if health.get('api_key_configured') else 'no'}"
)
st.caption(health.get("message", ""))
st.caption(f"Environment variable for this provider: {environment_keys.get(health.get('provider'), 'n/a')}")

if st.button("Test connection"):
    with st.spinner("Testing provider connection…"):
        result = provider_health(get_settings())
    if result.get("ok"):
        st.success(result.get("message", "Connection OK"))
    else:
        st.error(result.get("message", "Connection failed"))
    llm_health(force=True)

st.divider()
st.subheader("Retrieval and chunking")
with st.form("retrieval-form"):
    top_k = st.number_input("Top-k per query", 1, 30, int(settings.top_k))
    per_paper_k = st.number_input("Minimum evidence per paper", 1, 20, int(settings.per_paper_k), help="Balances retrieval so one paper cannot dominate.")
    threshold = st.slider("Relevance threshold", 0.0, 0.9, float(settings.relevance_threshold), 0.01)
    chunk_size = st.number_input("Chunk size (characters)", 300, 4000, int(settings.chunk_size), step=50)
    chunk_overlap = st.number_input("Chunk overlap (characters)", 0, 1000, int(settings.chunk_overlap), step=25)
    embedding_backend = st.selectbox(
        "Embedding backend",
        options=["auto", "sentence-transformers", "hashing"],
        index=["auto", "sentence-transformers", "hashing"].index(settings.embedding_backend)
        if settings.embedding_backend in {"auto", "sentence-transformers", "hashing"}
        else 0,
        help="auto uses Sentence-Transformers when available and falls back to a deterministic hashing embedder.",
    )
    embedding_model = st.text_input("Embedding model", value=settings.embedding_model)
    save_retrieval = st.form_submit_button("Save retrieval settings")

if save_retrieval:
    save_settings(
        {
            "top_k": int(top_k),
            "per_paper_k": int(per_paper_k),
            "relevance_threshold": float(threshold),
            "chunk_size": int(chunk_size),
            "chunk_overlap": int(chunk_overlap),
            "embedding_backend": embedding_backend,
            "embedding_model": embedding_model.strip(),
        }
    )
    refresh_services()
    st.success("Retrieval settings saved. Changing chunking or embeddings creates a new collection — re-index your documents.")
    st.rerun()

st.divider()
st.subheader("Workflow limits")
with st.form("limits-form"):
    max_revisions = st.number_input("Maximum revision cycles", 1, 10, int(settings.max_revisions))
    max_retrievals = st.number_input("Maximum retrieval attempts", 1, 10, int(settings.max_retrieval_attempts))
    max_upload = st.number_input("Maximum upload size (MB)", 1, 200, int(settings.max_upload_mb))
    max_papers = st.number_input("Maximum papers per request", 1, 20, int(settings.max_papers_per_request))
    save_limits = st.form_submit_button("Save workflow limits")

if save_limits:
    save_settings(
        {
            "max_revisions": int(max_revisions),
            "max_retrieval_attempts": int(max_retrievals),
            "max_upload_mb": int(max_upload),
            "max_papers_per_request": int(max_papers),
        }
    )
    refresh_services()
    st.success("Workflow limits saved.")
    st.rerun()

st.divider()
st.subheader("Runtime information")
st.markdown(
    f"""
- Settings file: `data/runtime/settings.json` (non-secret overrides only)
- Persistable keys: {", ".join(PERSISTABLE_FIELDS)}
- Database: `data/paperlens.db` · Vector store: `data/chroma` · Uploads: `data/uploads`
"""
)
if st.button("Reset settings to environment defaults"):
    reset_settings()
    refresh_services()
    st.success("Settings reset.")
    st.rerun()

st.caption(
    "Provider modes: Gemini and OpenAI-compatible endpoints (Groq, OpenAI, custom base URL) and Ollama for local "
    "inference. The deterministic engine is used when no provider is configured, so the workflow always runs."
)
