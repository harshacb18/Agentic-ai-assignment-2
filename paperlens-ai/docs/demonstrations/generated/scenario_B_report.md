# ScholarLens AI — Research Comparison Report

*Generated 2026-12-07T12:13:17+00:00 · run `RUN-1ccea02441` · provider: deterministic offline engine (no LLM) · embeddings: sentence-transformers · revisions: 1 · retrieval attempts: 1*


## 1. Executive summary

This report compares **2 research paper(s)** in response to the research question above. Retrieval produced 12 cited evidence passages; the Analysis Agent drafted 19 claims, of which **19 were verified**, 0 partially supported, 0 flagged as not directly comparable, 0 unsupported and 0 contradictory.

**Key verified findings**
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” ([P1, logical p. 1, EV-1ccea024-003])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” ([P1, logical p. 7, Results, EV-1ccea024-001])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.” ([P1, logical p. 2, Abstract, EV-1ccea024-002])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” ([P1, logical p. 5, Dataset, EV-1ccea024-006])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” ([P1, logical p. 5, Dataset, EV-1ccea024-006])


## 2. Research question

Which of the selected studies detects intrusions better, and can that be concluded from the reported accuracy?

## 3. Selected research papers

| # | Title | Authors | Year | Kind | Pages | Source |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection | A. Fixture, B. Fixture | 2024 | **CONTROLLED SYNTHETIC FIXTURE** | 10 | not available |
| P2 | Synthetic Study B — LSTM Sequence Model for Intrusion Detection | C. Fixture, D. Fixture | 2024 | **CONTROLLED SYNTHETIC FIXTURE** | 10 | not available |

## 4. Comparison methodology

1. **Retrieval** — the Retrieval Agent planned dimension-specific queries and retrieved passages from each selected paper separately, avoiding one paper dominating the evidence set.
2. **Analysis** — the Analysis Agent restated reported methods, datasets, metrics and results, citing an evidence ID for every factual claim. Missing information is marked *Not reported in retrieved evidence*.
3. **Verification** — the Verification Agent independently resolved every citation, confirmed page references, checked that each number appears in the cited passage, assessed comparability of the experimental conditions and scanned for contradictions.
4. **Routing** — claims that failed verification were sent back for revision or escalated to human review; only verified or explicitly labelled statements enter this report.
5. **Bounded loops** — 1 revision cycle(s) and 1 retrieval attempt(s) were used (configured maximum three each).

## 5. Research comparison matrix

Cells marked *Not reported in retrieved evidence* are gaps in the indexed evidence, not values of zero.

| Dimension | P1 | P2 |
| --- | --- | --- |
| Research objective | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research … | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and mus… |
| Proposed methodology | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test… | Synthetic Study B — LSTM Sequence Model for Intrusion Detection uses LSTM: “# Synthetic Study B — LSTM Sequence Model for Intrusion Detection Title: Synthetic Study B — LSTM Sequence Model for Intrusion Detection Authors: C.” |
| Algorithms / models | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Algorithms / models: “Abstract We investigate a long short-term memory (LSTM) network with categorical feature embeddings for intrusion detection on UNSW-NB15.” |
| Dataset | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection evaluates on UNSW-NB15: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.” |
| Experimental setup | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Experimental setup: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” |
| Evaluation metrics | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-… | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Evaluation metrics: “Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split.” |
| Reported results | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017. | Synthetic Study B — LSTM Sequence Model for Intrusion Detection reports accuracy = 99% on UNSW-NB15; precision = 98.6% on UNSW-NB15; recall = 98.2% on UNSW-NB15. |
| Limitations | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Limitations: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.” |
| Research gaps | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper… | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must nev… |

## 6. Published findings (as reported in the cited papers)

- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” [P1, logical p. 1, EV-1ccea024-003] [P1, logical p. 3, Introduction, EV-1ccea024-005] `CLM-1ccea024-002`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” [P1, logical p. 7, Results, EV-1ccea024-001] [P1, logical p. 2, Abstract, EV-1ccea024-002] `CLM-1ccea024-003`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.” [P1, logical p. 2, Abstract, EV-1ccea024-002] [P1, logical p. 1, EV-1ccea024-003] `CLM-1ccea024-004`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” [P1, logical p. 5, Dataset, EV-1ccea024-006] [P1, logical p. 9, Limitations, EV-1ccea024-004] `CLM-1ccea024-005`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” [P1, logical p. 5, Dataset, EV-1ccea024-006] [P1, logical p. 9, Limitations, EV-1ccea024-004] `CLM-1ccea024-006`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” [P1, logical p. 7, Results, EV-1ccea024-001] [P1, logical p. 2, Abstract, EV-1ccea024-002] `CLM-1ccea024-007`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017. [P1, logical p. 7, Results, EV-1ccea024-001] [P1, logical p. 2, Abstract, EV-1ccea024-002] `CLM-1ccea024-008`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.” [P1, logical p. 9, Limitations, EV-1ccea024-004] [P1, logical p. 7, Results, EV-1ccea024-001] `CLM-1ccea024-009`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” [P1, logical p. 1, EV-1ccea024-003] [P1, logical p. 7, Results, EV-1ccea024-001] `CLM-1ccea024-010`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” [P2, logical p. 1, EV-1ccea024-008] [P2, logical p. 5, Dataset, EV-1ccea024-007] `CLM-1ccea024-011`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection uses LSTM: “# Synthetic Study B — LSTM Sequence Model for Intrusion Detection Title: Synthetic Study B — LSTM Sequence Model for Intrusion Detection Authors: C.” [P2, logical p. 1, EV-1ccea024-008] [P2, logical p. 2, Abstract, EV-1ccea024-012] `CLM-1ccea024-012`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Algorithms / models: “Abstract We investigate a long short-term memory (LSTM) network with categorical feature embeddings for intrusion detection on UNSW-NB15.” [P2, logical p. 2, Abstract, EV-1ccea024-012] [P2, logical p. 5, Dataset, EV-1ccea024-007] `CLM-1ccea024-013`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection evaluates on UNSW-NB15: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.” [P2, logical p. 5, Dataset, EV-1ccea024-007] [P2, logical p. 6, Experimental Setup, EV-1ccea024-009] `CLM-1ccea024-014`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Experimental setup: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” [P2, logical p. 6, Experimental Setup, EV-1ccea024-009] [P2, logical p. 1, EV-1ccea024-008] `CLM-1ccea024-015`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Evaluation metrics: “Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split.” [P2, logical p. 7, Results, EV-1ccea024-010] [P2, logical p. 10, Conclusion, EV-1ccea024-011] `CLM-1ccea024-016`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection reports accuracy = 99% on UNSW-NB15; precision = 98.6% on UNSW-NB15; recall = 98.2% on UNSW-NB15. [P2, logical p. 7, Results, EV-1ccea024-010] [P2, logical p. 10, Conclusion, EV-1ccea024-011] `CLM-1ccea024-017`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Limitations: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.” [P2, logical p. 5, Dataset, EV-1ccea024-007] [P2, logical p. 6, Experimental Setup, EV-1ccea024-009] `CLM-1ccea024-018`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” [P2, logical p. 1, EV-1ccea024-008] [P2, logical p. 5, Dataset, EV-1ccea024-007] `CLM-1ccea024-019`

## 7. Interpretation and analysis (AI-generated — not published findings)

Draft comparison summary

- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017.
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.”
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.”

- Accuracy of 99% on UNSW-NB15 and 98% on CIC-IDS2017 are reported under each paper's own experimental conditions. The higher value does not establish superiority, because results were obtained on different datasets (CIC-IDS2017, UNSW-NB15), so a higher value does not establish a better method. Direct superiority cannot be established from these reported results. [P2, logical p. 7, Results, EV-1ccea024-010] [P2, logical p. 10, Conclusion, EV-1ccea024-011] [P1, logical p. 7, Results, EV-1ccea024-001] [P1, logical p. 2, Abstract, EV-1ccea024-002] `CLM-1ccea024-001`

## 8. Methodological differences

- **Dataset** differs across papers: P1 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured … P2 — Synthetic Study B — LSTM Sequence Model for Intrusion Detection evaluates on UNSW-NB15: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.”

- **Methodology** differs across papers: P1 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score… P2 — Synthetic Study B — LSTM Sequence Model for Intrusion Detection uses LSTM: “# Synthetic Study B — LSTM Sequence Model for Intrusion Detection Title: Synthetic Study B — LSTM Sequence Model for Intrusion Detection Author…

- **Experimental setup** differs across papers: P1 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” P2 — Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Experimental setup: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.”

- **Comparability** (evaluation_metrics) — not directly comparable: Different evaluation metrics are reported (accuracy, precision), so the values measure different things.

- **Comparability** (reported_results) — not directly comparable: Different evaluation metrics are reported (F1-score, accuracy, precision, recall), so the values measure different things.

## 9. Reported experimental results

| Paper | Metric | Value | Unit | Dataset | Evaluation context | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| P2 | accuracy | 99 | % | UNSW-NB15 | ## 6. Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split. Multi-class r… | [P2, logical p. 7, Results, EV-1ccea024-010] |
| P2 | accuracy | 98 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-1ccea024-001] |
| P1 | accuracy | 98 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-1ccea024-001] |
| P1 | precision | 97.4 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-1ccea024-001] |
| P1 | F1-score | 97.1 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-1ccea024-001] |
| P2 | precision | 98.6 | % | UNSW-NB15 | ## 6. Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split. Multi-class r… | [P2, logical p. 7, Results, EV-1ccea024-010] |
| P2 | recall | 98.2 | % | UNSW-NB15 | ## 6. Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split. Multi-class r… | [P2, logical p. 7, Results, EV-1ccea024-010] |

## 10. Comparability assessment

| Dimension | Classification | Reason |
| --- | --- | --- |
| evaluation_metrics | Not directly comparable | Different evaluation metrics are reported (accuracy, precision), so the values measure different things. |
| reported_results | Not directly comparable | Different evaluation metrics are reported (F1-score, accuracy, precision, recall), so the values measure different things. |

## 11. Contradictory or unsupported findings

No contradictory or unsupported claim remained after verification and revision. Claims rejected during earlier revisions are listed in the verification audit (Section 17).

## 12. Research gaps

No dimension was entirely missing from the retrieved evidence.

## 13. Limitations

- Findings are limited to the passages retrieved from the indexed documents; absence of evidence is not evidence of absence.
- Reported values are reproduced as stated by the authors; this system does not re-run experiments.
- Comparisons are only as reliable as the reported evaluation conditions (dataset, split, metric definition, class balance).
- Verification is rule-based plus (optionally) an LLM second opinion; it reduces but cannot eliminate the risk of misreading an author's intent.
- Embedding backend used for this run: sentence-transformers. Different backends change retrieval ranking.
- **This run includes controlled synthetic fixtures.** They are labelled and must not be cited as published research.

## 14. Human review status

No human review was required for this run; all included claims passed verification.

## 15. Conclusion

Across the 2 selected papers, 18 verified published finding(s) are reported in Section 6 and their sources are listed in Section 16. Because the reported results were produced under different experimental conditions, this report does not rank the methods; it reports what each paper states and flags the differences.

## 16. References and citations

**Papers**

- [P1] Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection. A. Fixture, B. Fixture. 2024. 
  - ⚠ Controlled synthetic fixture created for verification testing — not published research.
- [P2] Synthetic Study B — LSTM Sequence Model for Intrusion Detection. C. Fixture, D. Fixture. 2024. 
  - ⚠ Controlled synthetic fixture created for verification testing — not published research.

**Evidence passages**

| Evidence | Paper | PDF page | Section | Retrieval score | Chunk |
| --- | --- | --- | --- | --- | --- |
| EV-1ccea024-001 | P1 | 7 | Results | 0.631 | paper-29ffb7b84c63-p7-c0 |
| EV-1ccea024-002 | P1 | 2 | Abstract | 0.525 | paper-29ffb7b84c63-p2-c0 |
| EV-1ccea024-003 | P1 | 1 | not detected | 0.449 | paper-29ffb7b84c63-p1-c0 |
| EV-1ccea024-004 | P1 | 9 | Limitations | 0.414 | paper-29ffb7b84c63-p9-c0 |
| EV-1ccea024-005 | P1 | 3 | Introduction | 0.409 | paper-29ffb7b84c63-p3-c0 |
| EV-1ccea024-006 | P1 | 5 | Dataset | 0.403 | paper-29ffb7b84c63-p5-c0 |
| EV-1ccea024-007 | P2 | 5 | Dataset | 0.508 | paper-c81c7165c335-p5-c0 |
| EV-1ccea024-008 | P2 | 1 | not detected | 0.476 | paper-c81c7165c335-p1-c0 |
| EV-1ccea024-009 | P2 | 6 | Experimental Setup | 0.487 | paper-c81c7165c335-p6-c0 |
| EV-1ccea024-010 | P2 | 7 | Results | 0.473 | paper-c81c7165c335-p7-c0 |
| EV-1ccea024-011 | P2 | 10 | Conclusion | 0.444 | paper-c81c7165c335-p10-c0 |
| EV-1ccea024-012 | P2 | 2 | Abstract | 0.427 | paper-c81c7165c335-p2-c0 |

## 17. Verification audit summary

| Verification status | Claims |
| --- | --- |
| VERIFIED | 19 |
| PARTIALLY SUPPORTED | 0 |
| UNSUPPORTED | 0 |
| CONTRADICTORY | 0 |
| NOT COMPARABLE | 0 |
| HUMAN REVIEW REQUIRED | 0 |

**Deterministic checks executed:** citation_resolution, interpretation_label, numeric_presence, page_reference, support_overlap.
**Final citation integrity check:** passed (0 citations resolved).

Run metadata: provider `deterministic offline engine (no LLM)`, embeddings `sentence-transformers`, revision cycles `1`, retrieval attempts `1`, started `2026-12-07T12:13:17+00:00`.
