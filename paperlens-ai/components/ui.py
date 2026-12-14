"""Shared visual language for the PaperLens dashboard."""

from __future__ import annotations

from typing import Any

import streamlit as st

from schemas.models import (
    Claim,
    ClaimVerification,
    Comparability,
    DocumentMeta,
    Evidence,
    PaperKind,
    VerificationStatus,
)

STATUS_COLORS = {
    VerificationStatus.VERIFIED: ("#0f5132", "#d1e7dd"),
    VerificationStatus.PARTIALLY_SUPPORTED: ("#664d03", "#fff3cd"),
    VerificationStatus.UNSUPPORTED: ("#842029", "#f8d7da"),
    VerificationStatus.CONTRADICTORY: ("#6f1d1d", "#f5c2c7"),
    VerificationStatus.NOT_COMPARABLE: ("#3d3d3d", "#e2e3e5"),
    VerificationStatus.HUMAN_REVIEW_REQUIRED: ("#5a2a00", "#ffe5cc"),
}

STATUS_LABELS = {
    VerificationStatus.VERIFIED: "Verified",
    VerificationStatus.PARTIALLY_SUPPORTED: "Partially supported",
    VerificationStatus.UNSUPPORTED: "Unsupported",
    VerificationStatus.CONTRADICTORY: "Contradictory",
    VerificationStatus.NOT_COMPARABLE: "Not comparable",
    VerificationStatus.HUMAN_REVIEW_REQUIRED: "Human review",
}

COMPARABILITY_LABELS = {
    Comparability.DIRECTLY_COMPARABLE: "Directly comparable",
    Comparability.PARTIALLY_COMPARABLE: "Partially comparable",
    Comparability.NOT_DIRECTLY_COMPARABLE: "Not directly comparable",
    Comparability.INSUFFICIENT_EVIDENCE: "Insufficient evidence",
}

CSS = """
<style>
  :root {
    --sl-ink: #1c2130;
    --sl-muted: #5d6478;
    --sl-line: #e0e2ee;
    --sl-accent: #4f46e5;
    --sl-accent-soft: #eceafd;
    --sl-card: #ffffff;
    --sl-bg: #f5f6fa;
  }
  .stApp { background: var(--sl-bg); }
  .block-container { padding-top: 2.1rem; max-width: 1250px; }
  h1, h2, h3, h4 { color: var(--sl-ink); letter-spacing: -0.01em; }
  .sl-header { border-bottom: 2px solid var(--sl-accent); padding-bottom: .7rem; margin-bottom: 1.1rem; background: linear-gradient(180deg, #f0efff 0%, transparent 90%); border-radius: 0 0 4px 4px; }
  .sl-kicker { text-transform: uppercase; letter-spacing: .16em; font-size: .68rem; color: var(--sl-accent); font-weight: 600; }
  .sl-title { font-size: 1.85rem; font-weight: 700; margin: .15rem 0 .25rem; color: var(--sl-ink); }
  .sl-subtitle { color: var(--sl-muted); font-size: .95rem; margin: 0; }
  .sl-card { background: var(--sl-card); border: 1px solid var(--sl-line); border-radius: 10px; padding: .85rem 1rem; margin-bottom: .7rem; }
  .sl-metric { background: var(--sl-card); border: 1px solid var(--sl-line); border-left: 3px solid var(--sl-accent); border-radius: 8px; padding: .65rem .8rem; }
  .sl-metric .v { font-size: 1.5rem; font-weight: 700; color: var(--sl-ink); line-height: 1.15; }
  .sl-metric .l { font-size: .74rem; text-transform: uppercase; letter-spacing: .08em; color: var(--sl-muted); }
  .sl-badge { display: inline-block; padding: .12rem .48rem; border-radius: 999px; font-size: .71rem; font-weight: 600; letter-spacing: .02em; }
  .sl-chip { display:inline-block; background: var(--sl-accent-soft); color: #3730a3; border-radius: 6px; padding: .05rem .4rem; font-size: .72rem; margin: .1rem .18rem .1rem 0; font-family: ui-monospace, monospace; }
  .sl-cite { color: var(--sl-muted); font-size: .78rem; }
  .sl-quote { border-left: 3px solid var(--sl-line); padding-left: .75rem; color: #2b3a48; font-size: .87rem; }
  .sl-muted { color: var(--sl-muted); font-size: .84rem; }
  .sl-synthetic { background: #fff4e5; border: 1px solid #ffd8a8; color: #7a3e00; border-radius: 6px; padding: .3rem .55rem; font-size: .76rem; display: inline-block; }
  .sl-log { border-left: 3px solid var(--sl-line); padding: .35rem 0 .35rem .8rem; margin-left: .3rem; }
  .sl-log.ok { border-left-color: #2f9e6f; }
  .sl-log.warn { border-left-color: #d9930d; }
  .sl-log.fail { border-left-color: #c94b4b; }
  div[data-testid="stSidebarNav"] li a { font-size: .9rem; }
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str, kicker: str = "PaperLens AI") -> None:
    inject_css()
    st.markdown(
        f'<div class="sl-header"><div class="sl-kicker">{kicker}</div>'
        f'<div class="sl-title">{title}</div><p class="sl-subtitle">{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def metric_card(value: Any, label: str) -> str:
    return f'<div class="sl-metric"><div class="v">{value}</div><div class="l">{label}</div></div>'


def metric_row(items: list[tuple[Any, str]]) -> None:
    columns = st.columns(len(items))
    for column, (value, label) in zip(columns, items):
        column.markdown(metric_card(value, label), unsafe_allow_html=True)


def badge(text: str, fg: str = "#3730a3", bg: str = "#eceafd") -> str:
    return f'<span class="sl-badge" style="color:{fg};background:{bg}">{text}</span>'


def status_badge(status: VerificationStatus) -> str:
    fg, bg = STATUS_COLORS.get(status, ("#333", "#eee"))
    return badge(STATUS_LABELS.get(status, status.value), fg, bg)


def synthetic_badge(meta: DocumentMeta) -> str:
    if meta.kind == PaperKind.SYNTHETIC:
        return '<span class="sl-synthetic">CONTROLLED SYNTHETIC FIXTURE — not published research</span>'
    return ""


def paper_options(documents: list[DocumentMeta]) -> dict[str, str]:
    options: dict[str, str] = {}
    for meta in documents:
        suffix = " · synthetic fixture" if meta.kind == PaperKind.SYNTHETIC else ""
        options[meta.paper_id] = f"{meta.title[:80]}{suffix}"
    return options


def render_citations(claim: Claim, evidence: dict[str, Evidence]) -> str:
    chips = []
    for evidence_id in claim.evidence_ids:
        item = evidence.get(evidence_id)
        if item:
            chips.append(f'<span class="sl-chip">{item.citation}</span>')
        else:
            chips.append(f'<span class="sl-chip" style="background:#f8d7da;color:#842029">{evidence_id} · unresolved</span>')
    return "".join(chips)


def render_claim_card(
    claim: Claim,
    verification: ClaimVerification | None,
    evidence: dict[str, Evidence],
    show_original: bool = False,
) -> None:
    status = verification.status if verification else VerificationStatus.HUMAN_REVIEW_REQUIRED
    kind = "Published finding" if claim.kind.value == "published_finding" else "AI interpretation"
    st.markdown(
        f'<div class="sl-card">{status_badge(status)} '
        f'<span class="sl-muted"> · {kind} · dimension: {claim.dimension.replace("_", " ")}</span>'
        f'<div style="margin-top:.35rem">{claim.text}</div>'
        f'<div style="margin-top:.4rem">{render_citations(claim, evidence)}</div></div>',
        unsafe_allow_html=True,
    )
    if verification and verification.reason:
        st.caption(f"Verification: {verification.reason}")
    if show_original and verification and verification.original_text and verification.original_text != claim.text:
        st.markdown(
            f'<div class="sl-quote">Original draft: {verification.original_text}</div>', unsafe_allow_html=True
        )
    if claim.revision_note:
        st.caption(f"Revision reason: {claim.revision_note}")
    with st.expander("Evidence passages", expanded=False):
        for evidence_id in claim.evidence_ids:
            item = evidence.get(evidence_id)
            if not item:
                st.warning(f"Evidence {evidence_id} does not resolve to a retrieved passage.")
                continue
            st.markdown(
                f'**{evidence_id}** · {item.paper_title} · {item.page_ref}'
                + (f" · {item.section}" if item.section else "")
                + f" · score {item.score:.3f}"
            )
            st.markdown(f'<div class="sl-quote">{item.passage[:900]}</div>', unsafe_allow_html=True)


def disclosure_note() -> None:
    st.info(
        "**Data handling.** Retrieved passages are sent to the configured LLM provider only if a hosted provider "
        "is selected. With the deterministic offline engine or Ollama, no document text leaves this machine. "
        "Documents are treated as untrusted data: embedded instructions are never followed by the agents.",
        icon="🔒",
    )


def empty_state(message: str, hint: str = "") -> None:
    st.markdown(
        f'<div class="sl-card"><strong>{message}</strong>'
        + (f'<div class="sl-muted" style="margin-top:.3rem">{hint}</div>' if hint else "")
        + "</div>",
        unsafe_allow_html=True,
    )
