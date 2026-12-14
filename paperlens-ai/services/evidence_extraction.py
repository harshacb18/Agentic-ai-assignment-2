"""Deterministic extraction helpers: numbers, datasets, methods, key sentences.

All extraction is quote-based: claims built from these helpers restate what the
retrieved passage literally says, which is what makes them checkable by the
Verification Agent.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from schemas.models import NumericalResult

METRIC_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("accuracy", re.compile(r"\baccurac(?:y|ies)\b", re.I)),
    ("precision", re.compile(r"\bprecision\b", re.I)),
    ("recall", re.compile(r"\brecall\b", re.I)),
    ("F1-score", re.compile(r"\bf1[\s\-]?(?:score|measure)?\b", re.I)),
    ("false positive rate", re.compile(r"\bfalse[\s\-]positive rate\b|\bfpr\b", re.I)),
    ("detection rate", re.compile(r"\bdetection rate\b|\bdr\b", re.I)),
    ("AUC", re.compile(r"\bauc\b|\broc[\s\-]?auc\b", re.I)),
    ("error rate", re.compile(r"\berror rate\b", re.I)),
]

#: Metrics that are only meaningful as percentages; other numbers are ignored rather
#: than guessed so that years, dataset sizes and page numbers are never misread.
PERCENT_METRICS = {
    "accuracy",
    "precision",
    "recall",
    "f1-score",
    "detection rate",
    "false positive rate",
    "auc",
    "error rate",
}

_NUMBER_AFTER_METRIC = re.compile(
    r"(?P<metric>accuracy|precision|recall|f1[\s\-]?(?:score|measure)?|false[\s\-]positive rate|fpr|"
    r"detection rate|auc|roc[\s\-]?auc|error rate)\b[^.\n]{0,40}?(?<![\d.,])"
    r"(?P<value>\d{1,3}(?:\.\d{1,2})?)(?![\d])\s*(?P<unit>%|percent)?",
    re.I,
)

_NUMBER_THEN_METRIC = re.compile(
    r"(?<![\d.,])(?P<value>\d{1,3}(?:\.\d{1,2})?)(?![\d])\s*(?P<unit>%|percent)?\s*(?:of\s+)?"
    r"(?P<metric>accuracy|precision|recall|f1[\s\-]?(?:score|measure)?|detection rate|auc)\b",
    re.I,
)

DATASET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("CIC-IDS2017", re.compile(r"\bCIC[\s\-]?IDS[\s\-]?2017\b|\bCICIDS2017\b", re.I)),
    ("CSE-CIC-IDS2018", re.compile(r"\bCSE[\s\-]?CIC[\s\-]?IDS[\s\-]?2018\b|\bCIC[\s\-]?IDS[\s\-]?2018\b", re.I)),
    ("NSL-KDD", re.compile(r"\bNSL[\s\-]?KDD\b", re.I)),
    ("KDD Cup 99", re.compile(r"\bKDD[\s\-]?Cup[\s\-]?['’]?99\b|\bKDD99\b", re.I)),
    ("UNSW-NB15", re.compile(r"\bUNSW[\s\-]?NB[\s\-]?15\b", re.I)),
    ("Kitsune", re.compile(r"\bKitsune\b", re.I)),
    ("Bot-IoT", re.compile(r"\bBoT[\s\-]?IoT\b|\bBot[\s\-]?IoT\b", re.I)),
    ("TON-IoT", re.compile(r"\bTON[\s\-]?IoT\b", re.I)),
    ("LycoS-IDS2017", re.compile(r"\bLycoS[\s\-]?IDS[\s\-]?2017\b", re.I)),
    ("CIC-DDoS2019", re.compile(r"\bCIC[\s\-]?DDoS[\s\-]?2019\b", re.I)),
]

METHOD_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("LSTM", re.compile(r"\bLSTM\b|\blong short[\s\-]term memory\b", re.I)),
    ("CNN", re.compile(r"\bCNN\b|\bconvolutional neural network\b", re.I)),
    ("autoencoder ensemble", re.compile(r"\bautoencoder", re.I)),
    ("random forest", re.compile(r"\brandom forest\b", re.I)),
    ("XGBoost", re.compile(r"\bXGBoost\b", re.I)),
    ("SVM", re.compile(r"\bSVM\b|\bsupport vector\b", re.I)),
    ("MLP", re.compile(r"\bMLP\b|\bmulti[\s\-]?layer perceptron\b", re.I)),
    ("one-class SVM", re.compile(r"\bone[\s\-]class SVM\b|\bOCSVM\b", re.I)),
    ("local outlier factor", re.compile(r"\bLOF\b|\blocal outlier factor\b", re.I)),
    ("ensemble classifier", re.compile(r"\bensemble\b", re.I)),
    ("deep neural network", re.compile(r"\bdeep neural network\b|\bDNN\b", re.I)),
    ("transformer", re.compile(r"\btransformer\b", re.I)),
    ("GAN", re.compile(r"\bGAN\b|\bgenerative adversarial\b", re.I)),
    ("recurrent neural network", re.compile(r"\bRNN\b|\brecurrent neural network\b", re.I)),
    ("decision tree", re.compile(r"\bdecision tree\b", re.I)),
    ("gradient boosting", re.compile(r"\bgradient boost", re.I)),
]

SUPERIORITY_TERMS = (
    "superior",
    "outperforms",
    "outperformed",
    "better than",
    "best method",
    "state-of-the-art",
    "universally",
    "proves",
    "proven superior",
    "clearly better",
    "wins",
    "dominant",
    "surpasses",
)

OVERCLAIM_TERMS = (
    "universally",
    "proves",
    "guarantees",
    "always",
    "in every case",
    "without exception",
    "definitively",
)

_STOPWORDS = set(
    """a an the of and or to in on for with by from as is are was were be been being this that these those it its
    we our they their he she his her at which can could may might will would should must not no than then there
    here also such using used uses use into over under between within across about more most less least very only
    both each other others all any some many few several per via while whereas however thus therefore""".split()
)

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(\[])")


@dataclass
class SentenceMatch:
    sentence: str
    score: int
    index: int


def sentences(text: str) -> list[str]:
    flat = " ".join(text.split())
    parts = [part.strip() for part in _SENTENCE_SPLIT.split(flat) if part.strip()]
    return parts or ([flat] if flat else [])


def tokens(text: str) -> set[str]:
    return {token for token in re.findall(r"[a-zA-Z0-9][a-zA-Z0-9\-']+", text.lower()) if token not in _STOPWORDS and len(token) > 2}


def term_overlap(claim: str, passage: str) -> float:
    claim_terms = tokens(claim)
    if not claim_terms:
        return 0.0
    passage_terms = tokens(passage)
    return len(claim_terms & passage_terms) / len(claim_terms)


def detect_datasets(text: str) -> list[str]:
    found: list[str] = []
    for name, pattern in DATASET_PATTERNS:
        if pattern.search(text) and name not in found:
            found.append(name)
    return found


def detect_methods(text: str) -> list[str]:
    found: list[str] = []
    for name, pattern in METHOD_PATTERNS:
        if pattern.search(text) and name not in found:
            found.append(name)
    return found


def _normalise_metric(raw: str) -> str:
    lower = raw.lower().replace(" ", "-")
    if lower.startswith("f1"):
        return "F1-score"
    if "false" in lower or lower == "fpr":
        return "false positive rate"
    if "detection" in lower:
        return "detection rate"
    if "auc" in lower:
        return "AUC"
    if "error" in lower:
        return "error rate"
    return lower


def extract_numerical_results(text: str, dataset: str | None = None, evidence_id: str | None = None) -> list[NumericalResult]:
    """Extract metric/value pairs that are literally stated in *text*."""
    results: list[NumericalResult] = []
    seen: set[tuple[str, float]] = set()
    found_dataset = dataset or (detect_datasets(text)[0] if detect_datasets(text) else None)

    for pattern in (_NUMBER_AFTER_METRIC, _NUMBER_THEN_METRIC):
        for match in pattern.finditer(text):
            metric = _normalise_metric(match.group("metric"))
            try:
                value = float(match.group("value"))
            except (TypeError, ValueError):
                continue
            unit = "%" if (match.group("unit") or "").lower() in {"%", "percent"} else None
            if metric in PERCENT_METRICS:
                # Require an explicitly stated percentage so that "CIC-IDS2017" or
                # "2,401,553 flows" can never be read as an accuracy value.
                if unit != "%":
                    continue
                if not 0 < value <= 100:
                    continue
            if value == 0:
                continue
            key = (metric, value)
            if key in seen:
                continue
            seen.add(key)
            context = " ".join(text.split())[:220]
            results.append(
                NumericalResult(
                    metric=metric,
                    value=value,
                    unit=unit,
                    dataset=found_dataset,
                    context=context,
                    evidence_ids=[evidence_id] if evidence_id else [],
                )
            )
    results.sort(key=lambda item: item.value, reverse=True)
    return results[:6]


def best_sentences(text: str, dimension: str, limit: int = 2) -> list[str]:
    """Pick sentences that best match a research dimension (extractive, quote-safe)."""
    from rag.retriever import DIMENSION_QUERY_HINTS

    hint_terms = tokens(DIMENSION_QUERY_HINTS.get(dimension, dimension))
    scored: list[tuple[int, int, str]] = []
    for index, sentence in enumerate(sentences(text)):
        overlap = len(hint_terms & tokens(sentence))
        length_bonus = 1 if 40 <= len(sentence) <= 400 else 0
        scored.append((overlap * 2 + length_bonus, index, sentence))
    scored.sort(key=lambda item: (-item[0], item[1]))
    chosen = [sentence for score, _, sentence in scored[:limit] if score > 0]
    if not chosen:
        chosen = [sentence for _, _, sentence in scored[:1]]
    return chosen


def trim_quote(text: str, limit: int = 420) -> str:
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    cut = clean[:limit]
    last_period = cut.rfind(". ")
    if last_period > limit * 0.5:
        return cut[: last_period + 1]
    return cut.rstrip() + "…"


def contains_superiority_language(text: str) -> bool:
    lower = text.lower()
    return any(term in lower for term in SUPERIORITY_TERMS)


def contains_overclaim_language(text: str) -> bool:
    lower = text.lower()
    return any(term in lower for term in OVERCLAIM_TERMS)


def value_present(passage: str, value: float) -> bool:
    """True when the number (in any reasonable formatting) appears in the passage."""
    for candidate in {f"{value:g}", f"{value:.1f}", f"{value:.2f}", str(int(value)) if value == int(value) else ""}:
        if candidate and re.search(rf"(?<![\d.]){re.escape(candidate)}(?![\d])", passage):
            return True
    return False
