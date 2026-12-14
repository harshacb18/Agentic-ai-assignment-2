"""Paper Library: upload, index, inspect and remove research documents."""

from __future__ import annotations

import streamlit as st

from components.demo import fixture_map
from components.runtime import manager, refresh_services
from components.ui import empty_state, metric_row, page_header, synthetic_badge

page_header("Paper library", "Upload, index and inspect the documents the agents can cite.")

mgr = manager()
library = mgr.stats()

metric_row(
    [
        (library.get("papers", 0), "Documents"),
        (library.get("indexed", 0), "Indexed"),
        (library.get("chunks", 0), "Chunks"),
        (library.get("synthetic", 0), "Synthetic fixtures"),
    ]
)

st.subheader("Add documents")
upload_column, sample_column = st.columns([3, 2])
with upload_column:
    uploads = st.file_uploader(
        "Upload PDF, TXT or Markdown files",
        type=["pdf", "txt", "md", "markdown"],
        accept_multiple_files=True,
        help="Maximum size and supported types are enforced server-side. Duplicate content is detected by SHA-256.",
    )
    if uploads and st.button("Index uploaded documents", type="primary"):
        progress = st.progress(0.0)
        results = []
        for index, upload in enumerate(uploads, start=1):
            report = mgr.ingest_upload(upload.getvalue(), upload.name)
            results.append((upload.name, report))
            progress.progress(index / len(uploads))
        for name, report in results:
            if report.meta and report.ok:
                st.success(f"{name}: indexed {report.meta.chunk_count} chunks across {report.meta.page_count} pages.")
            elif report.meta and report.error:
                details = "; ".join(report.meta.warnings)
                st.error(f"{name}: {report.error} {details}")
            else:
                st.error(f"{name}: {report.error}")
            for warning in report.warnings:
                if report.ok:
                    st.warning(warning)
        refresh_services()

with sample_column:
    st.markdown("**Demonstration documents**")
    st.caption(
        "Synthetic fixtures (clearly labelled controlled demonstrations) plus any genuine open-access PDFs "
        "you downloaded with `python scripts/download_samples.py`."
    )
    if st.button("Load sample documents", use_container_width=True):
        with st.spinner("Indexing sample documents…"):
            reports = mgr.load_samples()
            fixture_map(mgr)
        indexed = sum(1 for report in reports if report.ok)
        st.success(f"{indexed}/{len(reports)} sample documents indexed.")
        for report in reports:
            if not report.ok and report.error:
                st.warning(report.error)
        refresh_services()
    st.caption("Genuine papers: `python scripts/download_samples.py` then reload this page.")

st.divider()
st.subheader("Indexed documents")
documents = mgr.list_documents()
if not documents:
    empty_state("No documents indexed yet.", "Upload a PDF or load the sample documents above.")
    st.stop()

for meta in documents:
    with st.container(border=True):
        header_left, header_right = st.columns([4, 1])
        with header_left:
            st.markdown(f"#### {meta.title}")
            st.markdown(synthetic_badge(meta), unsafe_allow_html=True)
            st.caption(
                f"{meta.display_authors} · {meta.display_year} · {meta.page_count} pages · "
                f"{meta.chunk_count} chunks · status **{meta.status.value}** · kind **{meta.kind.value}**"
            )
            if meta.doi:
                st.caption(f"DOI: {meta.doi}")
            if meta.source_url:
                st.caption(f"Source: {meta.source_url}")
            if meta.license:
                st.caption(f"Licence: {meta.license}")
            for warning in meta.warnings:
                st.warning(warning, icon="⚠️")
        with header_right:
            if st.button("Preview", key=f"preview-{meta.paper_id}", use_container_width=True):
                st.session_state[f"show-preview-{meta.paper_id}"] = not st.session_state.get(
                    f"show-preview-{meta.paper_id}", False
                )
            if st.button("Re-index", key=f"reindex-{meta.paper_id}", use_container_width=True):
                with st.spinner("Re-indexing…"):
                    report = mgr.reindex(meta.paper_id)
                if report.ok:
                    st.success("Re-indexed.")
                    refresh_services()
                else:
                    st.error(report.error or "Re-index failed.")
            if st.button("Delete", key=f"delete-{meta.paper_id}", use_container_width=True):
                mgr.delete(meta.paper_id)
                refresh_services()
                st.rerun()
        if st.session_state.get(f"show-preview-{meta.paper_id}"):
            st.markdown("**Indexed passages preview**")
            st.text(mgr.preview(meta.paper_id))

st.divider()
st.caption(
    "Documents are stored under `data/uploads` and indexed into a persistent ChromaDB collection. "
    "Delete removes both the stored file and its vectors."
)
