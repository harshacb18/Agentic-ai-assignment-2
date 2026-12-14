"""Reports: preview and export generated research reports."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.results import load_state, matrix_of, verifications_of
from components.runtime import manager, repository
from components.ui import empty_state, page_header
from schemas.models import ComparisonMatrix, DocumentMeta
from services.report_generator import matrix_to_csv, markdown_to_pdf, verification_to_csv

page_header("Reports", "Generated research reports with citations, comparability notes and audit trail.")

repo = repository()
mgr = manager()
reports = repo.list_reports(limit=50)
if not reports:
    empty_state("No reports generated yet.", "Run a comparison; the Report Agent stores a downloadable report for every approved run.")
    st.stop()

labels = {
    report.report_id: (
        f"{report.created_at[:19]} · {report.title[:70]}"
        + (" · PROVISIONAL" if report.provisional else "")
    )
    for report in reports
}
selected_id = st.selectbox("Report", options=list(labels.keys()), format_func=lambda value: labels[value])
report = next(item for item in reports if item.report_id == selected_id)

columns = st.columns(5)
columns[0].metric("Verified findings", report.verified_claim_count)
columns[1].metric("Unresolved claims", report.unresolved_claims)
columns[2].metric("Citations checked", report.citations_checked)
columns[3].metric("Integrity", "passed" if report.integrity_passed else "FAILED")
columns[4].metric("Status", "provisional" if report.provisional else "final")

if report.provisional:
    st.warning(
        "**Provisional report.** Human review was unresolved when this report was generated. "
        "Unsupported claims are excluded; unresolved issues remain listed.", icon="⏳",
    )
for note in report.integrity_notes:
    st.caption(f"Integrity note: {note}")

tab_preview, tab_exports, tab_audit = st.tabs(["Preview", "Exports", "Audit export"])

with tab_preview:
    st.markdown(report.markdown)

state = load_state(repo, report.run_id) or {}
papers: dict[str, DocumentMeta] = {}
for paper_id in state.get("selected_paper_ids", []):
    meta = mgr.get(paper_id)
    if meta:
        papers[paper_id] = meta

with tab_exports:
    st.download_button(
        "Download Markdown",
        data=report.markdown.encode("utf-8"),
        file_name=f"{report.report_id}.md",
        mime="text/markdown",
        use_container_width=True,
    )
    try:
        pdf = markdown_to_pdf(report.markdown, report.title)
        st.download_button(
            "Download PDF",
            data=pdf,
            file_name=f"{report.report_id}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    except Exception as exc:  # pragma: no cover
        st.warning(f"PDF export unavailable: {exc}")
    matrix = matrix_of(state)
    if matrix.cells and papers:
        st.download_button(
            "Download comparison matrix (CSV)",
            data=matrix_to_csv(matrix, papers).encode("utf-8"),
            file_name=f"{report.report_id}_matrix.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.caption("No comparison matrix stored for this run.")

with tab_audit:
    verifications = verifications_of(state)
    if verifications:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Claim": verdict.claim_id,
                        "Status": verdict.status.value,
                        "Checks": ", ".join(verdict.checks),
                        "Reason": verdict.reason,
                        "Evidence": ", ".join(verdict.supporting_evidence_ids),
                    }
                    for verdict in verifications.values()
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )
        st.download_button(
            "Download verification audit (CSV)",
            data=verification_to_csv(verifications).encode("utf-8"),
            file_name=f"{report.report_id}_verification_audit.csv",
            mime="text/csv",
        )
    else:
        st.caption("No verification data stored for this run.")

st.divider()
st.dataframe(
    pd.DataFrame(
        [
            {
                "Report": item.report_id,
                "Title": item.title[:80],
                "Created": item.created_at[:19],
                "Provisional": item.provisional,
                "Verified claims": item.verified_claim_count,
                "Integrity": item.integrity_passed,
            }
            for item in reports
        ]
    ),
    use_container_width=True,
    hide_index=True,
)
