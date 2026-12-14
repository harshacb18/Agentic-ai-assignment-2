"""Shared rendering helpers for workflow results."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from schemas.models import (
    Claim,
    ClaimKind,
    ClaimVerification,
    Comparability,
    ComparisonMatrix,
    DocumentMeta,
    Evidence,
    VerificationReport,
    VerificationStatus,
)
from services.comparison_engine import DIMENSION_LABELS
from components.ui import (
    COMPARABILITY_LABELS,
    STATUS_LABELS,
    empty_state,
    render_claim_card,
    status_badge,
)

APPROVED = {
    VerificationStatus.VERIFIED,
    VerificationStatus.PARTIALLY_SUPPORTED,
    VerificationStatus.NOT_COMPARABLE,
}


def load_state(repo, run_id: str) -> dict[str, Any] | None:
    record = repo.get_run(run_id)
    return record.get("state") if record else None


def claims_of(state: dict[str, Any]) -> list[Claim]:
    return [Claim.model_validate(item) for item in state.get("draft_claims", [])]


def verifications_of(state: dict[str, Any]) -> dict[str, ClaimVerification]:
    raw = state.get("verification") or {}
    if not raw:
        return {}
    try:
        report = VerificationReport.model_validate(raw)
    except Exception:
        return {}
    return {item.claim_id: item for item in report.verifications}


def evidence_of(state: dict[str, Any]) -> dict[str, Evidence]:
    return {item["evidence_id"]: Evidence.model_validate(item) for item in state.get("evidence", [])}


def matrix_of(state: dict[str, Any]) -> ComparisonMatrix:
    raw = state.get("comparison_matrix") or {}
    return ComparisonMatrix.model_validate(raw) if raw else ComparisonMatrix()


def approved_claims(state: dict[str, Any]) -> list[tuple[Claim, ClaimVerification]]:
    verifications = verifications_of(state)
    excluded = set(state.get("excluded_claim_ids", []))
    result = []
    for claim in claims_of(state):
        verdict = verifications.get(claim.claim_id)
        if verdict and verdict.status in APPROVED and claim.claim_id not in excluded:
            result.append((claim, verdict))
    return result


def rejected_claims(state: dict[str, Any]) -> list[tuple[Claim, ClaimVerification]]:
    verifications = verifications_of(state)
    result = []
    for claim in claims_of(state):
        verdict = verifications.get(claim.claim_id)
        if verdict and verdict.status in {VerificationStatus.UNSUPPORTED, VerificationStatus.CONTRADICTORY}:
            result.append((claim, verdict))
    return result


def status_counts(state: dict[str, Any]) -> dict[str, int]:
    counts = {status.value: 0 for status in VerificationStatus}
    for verdict in verifications_of(state).values():
        counts[verdict.status.value] += 1
    return counts


def render_banners(state: dict[str, Any]) -> None:
    if state.get("workflow_status") == "failed":
        st.error("Workflow failed: " + "; ".join(state.get("errors", []) or ["unknown error"]))
    if state.get("provisional") or state.get("workflow_status") == "awaiting_human_review":
        st.warning(
            "**Provisional result.** Verification escalated at least one issue for human review. "
            "Only supported findings are shown; unresolved items are listed below and in the Human Review page.",
            icon="⏳",
        )
    integrity = state.get("integrity") or {}
    if integrity and integrity.get("passed") is False:
        st.error("Final integrity check failed: " + "; ".join(integrity.get("notes", [])))


def render_routing(state: dict[str, Any]) -> None:
    verification = state.get("verification") or {}
    counts = status_counts(state)
    routing = verification.get("routing") or state.get("routing") or "unknown"
    st.markdown(f"**Routing decision:** `{routing}`")
    order = [
        VerificationStatus.VERIFIED,
        VerificationStatus.PARTIALLY_SUPPORTED,
        VerificationStatus.UNSUPPORTED,
        VerificationStatus.CONTRADICTORY,
        VerificationStatus.NOT_COMPARABLE,
        VerificationStatus.HUMAN_REVIEW_REQUIRED,
    ]
    for row_start in (0, 3):
        _render_status_row(counts, order[row_start : row_start + 3])
    if verification.get("summary"):
        st.caption(verification["summary"])


def _render_status_row(counts: dict[str, int], statuses: list[VerificationStatus]) -> None:
    columns = st.columns(len(statuses))
    for column, status in zip(columns, statuses):
        fg, bg = {
            VerificationStatus.VERIFIED: ("#0f5132", "#d1e7dd"),
            VerificationStatus.PARTIALLY_SUPPORTED: ("#664d03", "#fff3cd"),
            VerificationStatus.UNSUPPORTED: ("#842029", "#f8d7da"),
            VerificationStatus.CONTRADICTORY: ("#6f1d1d", "#f5c2c7"),
            VerificationStatus.NOT_COMPARABLE: ("#3d3d3d", "#e2e3e5"),
            VerificationStatus.HUMAN_REVIEW_REQUIRED: ("#5a2a00", "#ffe5cc"),
        }[status]
        column.markdown(
            f'<div class="sl-metric"><div class="v">{counts[status.value]}</div>'
            f'<div class="l"><span class="sl-badge" style="color:{fg};background:{bg}">'
            f"{STATUS_LABELS[status]}</span></div></div>",
            unsafe_allow_html=True,
        )


def render_findings(state: dict[str, Any], original_comparison: bool = True) -> None:
    evidence = evidence_of(state)
    verifications = verifications_of(state)
    approved = approved_claims(state)
    published = [(claim, verdict) for claim, verdict in approved if claim.kind == ClaimKind.PUBLISHED_FINDING]
    interpretation = [(claim, verdict) for claim, verdict in approved if claim.kind == ClaimKind.INTERPRETATION]

    st.subheader("Published findings")
    if not published:
        empty_state("No published finding passed verification.", "Check the Verification Center for rejection reasons.")
    for claim, verdict in published:
        render_claim_card(claim, verdict, evidence)

    st.subheader("Interpretation and analysis (AI-generated)")
    st.caption("Statements below are labelled interpretation. They are not published findings.")
    if state.get("analysis_summary"):
        st.markdown(f"_{state['analysis_summary']}_")
    if not interpretation:
        st.caption("No interpretive claim was approved.")
    for claim, verdict in interpretation:
        render_claim_card(claim, verdict, evidence)

    rejected = rejected_claims(state)
    if rejected:
        st.subheader("Rejected or unresolved statements")
        for claim, verdict in rejected:
            render_claim_card(claim, verdict, evidence, show_original=True)
            if verdict.suggested_correction:
                st.markdown(f"**Suggested correction:** {verdict.suggested_correction}")


def render_matrix(state: dict[str, Any], papers: dict[str, DocumentMeta]) -> None:
    matrix = matrix_of(state)
    if not matrix.cells:
        st.info("No comparison matrix was produced for this run.")
        return
    titles = {pid: f"P{index}" for index, pid in enumerate(papers.keys(), start=1)}
    data = []
    for dimension in matrix.dimensions:
        row: dict[str, Any] = {"Dimension": DIMENSION_LABELS.get(dimension, dimension)}
        for cell in (item for item in matrix.cells if item.dimension == dimension):
            label = titles.get(cell.paper_id, cell.paper_id)
            row[label] = cell.value
        data.append(row)
    st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
    legend = " · ".join(f"{titles[pid]} = {meta.title[:70]}" for pid, meta in papers.items())
    st.caption(legend)

    if matrix.comparability:
        st.markdown("**Comparability assessment**")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Dimension": DIMENSION_LABELS.get(entry["dimension"], entry["dimension"]),
                        "Classification": COMPARABILITY_LABELS.get(Comparability(entry["level"]), entry["level"]),
                        "Reason": entry["reason"],
                    }
                    for entry in matrix.comparability
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )


def numeric_frame(state: dict[str, Any], papers: dict[str, DocumentMeta]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for claim, verdict in approved_claims(state):
        for number in claim.numerical_results:
            paper_id = claim.paper_ids[0] if claim.paper_ids else ""
            meta = papers.get(paper_id)
            rows.append(
                {
                    "paper": titles_for(papers).get(paper_id, paper_id),
                    "title": meta.title if meta else paper_id,
                    "metric": number.metric,
                    "value": number.value,
                    "unit": number.unit or "",
                    "dataset": number.dataset or "not stated",
                    "comparability": COMPARABILITY_LABELS.get(claim.comparability or Comparability.INSUFFICIENT_EVIDENCE),
                    "status": STATUS_LABELS.get(verdict.status, verdict.status.value),
                }
            )
    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame
    return frame.drop_duplicates(subset=["paper", "metric", "value", "dataset"])


def titles_for(papers: dict[str, DocumentMeta]) -> dict[str, str]:
    return {pid: f"P{index}" for index, pid in enumerate(papers.keys(), start=1)}


def render_numeric_chart(state: dict[str, Any], papers: dict[str, DocumentMeta]) -> None:
    frame = numeric_frame(state, papers)
    if frame.empty:
        st.info("No verified numerical result is available for a chart. Charts are never drawn from unverified data.")
        return
    percentage = frame[frame["unit"] == "%"]
    if percentage.empty:
        st.info("Verified numbers exist but without percentage units; no chart is drawn to avoid misleading scales.")
        return
    try:
        import plotly.express as px

        figure = px.bar(
            percentage,
            x="metric",
            y="value",
            color="paper",
            barmode="group",
            text="dataset",
            labels={"metric": "Metric", "value": "Reported value (%)", "paper": "Paper"},
            title="Reported values from verified claims",
        )
        figure.update_traces(textposition="outside", cliponaxis=False)
        figure.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            legend_title_text="Paper",
            yaxis_range=[0, max(105, float(percentage["value"].max()) + 8)],
            margin=dict(l=10, r=10, t=50, b=10),
        )
        st.plotly_chart(figure, use_container_width=True)
        if set(percentage["dataset"]) != {"not stated"} and percentage["dataset"].nunique() > 1:
            st.warning(
                "Bars show each paper's own reported values on **different datasets** (labelled on each bar). "
                "This is not a ranking and does not establish that one method is better.",
                icon="⚠️",
            )
        else:
            st.caption("Values are reported percentages from verified claims; dataset labels are shown on each bar.")
    except Exception as exc:  # pragma: no cover - plotting fallback
        st.info(f"Chart could not be rendered ({exc}). The underlying table is available below.")
    st.dataframe(frame, use_container_width=True, hide_index=True)
