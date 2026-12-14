# ScholarLens AI — Research Comparison Report

*Generated 2026-12-07T12:13:21+00:00 · run `RUN-7af1cf268e` · provider: deterministic offline engine (no LLM) · embeddings: sentence-transformers · revisions: 1 · retrieval attempts: 1*


## 1. Executive summary

This report compares **2 research paper(s)** in response to the research question above. Retrieval produced 12 cited evidence passages; the Analysis Agent drafted 18 claims, of which **18 were verified**, 0 partially supported, 0 flagged as not directly comparable, 0 unsupported and 0 contradictory.

**Key verified findings**
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” ([P1, logical p. 7, Results, EV-7af1cf26-001])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” ([P1, logical p. 4, Methodology, EV-7af1cf26-005])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” ([P1, logical p. 4, Methodology, EV-7af1cf26-005])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” ([P1, logical p. 5, Dataset, EV-7af1cf26-004])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “Experimental Setup Experiments run on a workstation with one NVIDIA GPU, 32 GB of RAM and Python 3.11.” ([P1, logical p. 6, Experimental Setup, EV-7af1cf26-003])


## 2. Research question

Compare the reported accuracy and datasets of the selected studies.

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
| Research objective | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-… | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research objective: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” |
| Proposed methodology | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection uses LSTM: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.” |
| Algorithms / models | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Algorithms / models: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.” |
| Dataset | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection evaluates on UNSW-NB15: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.” |
| Experimental setup | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “Experimental Setup Experiments run on a workstation with one NVIDIA GPU, 32 GB of RAM and Python 3.11.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Experimental setup: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” |
| Evaluation metrics | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-… | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Evaluation metrics: “Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split.” |
| Reported results | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017. | Synthetic Study B — LSTM Sequence Model for Intrusion Detection reports accuracy = 99% on UNSW-NB15; precision = 98.6% on UNSW-NB15; recall = 98.2% on UNSW-NB15. |
| Limitations | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Limitations: “Limitations Only binary classification is evaluated.” |
| Research gaps | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS20… | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research gaps: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” |

## 6. Published findings (as reported in the cited papers)

- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” [P1, logical p. 7, Results, EV-7af1cf26-001] [P1, logical p. 9, Limitations, EV-7af1cf26-002] `CLM-7af1cf26-001`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” [P1, logical p. 4, Methodology, EV-7af1cf26-005] [P1, logical p. 7, Results, EV-7af1cf26-001] `CLM-7af1cf26-002`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” [P1, logical p. 4, Methodology, EV-7af1cf26-005] [P1, logical p. 2, Abstract, EV-7af1cf26-006] `CLM-7af1cf26-003`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” [P1, logical p. 5, Dataset, EV-7af1cf26-004] [P1, logical p. 9, Limitations, EV-7af1cf26-002] `CLM-7af1cf26-004`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “Experimental Setup Experiments run on a workstation with one NVIDIA GPU, 32 GB of RAM and Python 3.11.” [P1, logical p. 6, Experimental Setup, EV-7af1cf26-003] [P1, logical p. 5, Dataset, EV-7af1cf26-004] `CLM-7af1cf26-005`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” [P1, logical p. 7, Results, EV-7af1cf26-001] [P1, logical p. 2, Abstract, EV-7af1cf26-006] `CLM-7af1cf26-006`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017. [P1, logical p. 7, Results, EV-7af1cf26-001] [P1, logical p. 2, Abstract, EV-7af1cf26-006] `CLM-7af1cf26-007`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.” [P1, logical p. 9, Limitations, EV-7af1cf26-002] [P1, logical p. 7, Results, EV-7af1cf26-001] `CLM-7af1cf26-008`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” [P1, logical p. 7, Results, EV-7af1cf26-001] [P1, logical p. 9, Limitations, EV-7af1cf26-002] `CLM-7af1cf26-009`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research objective: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” [P2, logical p. 6, Experimental Setup, EV-7af1cf26-007] [P2, logical p. 7, Results, EV-7af1cf26-008] `CLM-7af1cf26-010`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection uses LSTM: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.” [P2, logical p. 4, Methodology, EV-7af1cf26-011] [P2, logical p. 6, Experimental Setup, EV-7af1cf26-007] `CLM-7af1cf26-011`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Algorithms / models: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.” [P2, logical p. 4, Methodology, EV-7af1cf26-011] [P2, logical p. 6, Experimental Setup, EV-7af1cf26-007] `CLM-7af1cf26-012`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection evaluates on UNSW-NB15: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.” [P2, logical p. 5, Dataset, EV-7af1cf26-009] [P2, logical p. 6, Experimental Setup, EV-7af1cf26-007] `CLM-7af1cf26-013`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Experimental setup: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” [P2, logical p. 6, Experimental Setup, EV-7af1cf26-007] [P2, logical p. 4, Methodology, EV-7af1cf26-011] `CLM-7af1cf26-014`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Evaluation metrics: “Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split.” [P2, logical p. 7, Results, EV-7af1cf26-008] [P2, logical p. 10, Conclusion, EV-7af1cf26-010] `CLM-7af1cf26-015`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection reports accuracy = 99% on UNSW-NB15; precision = 98.6% on UNSW-NB15; recall = 98.2% on UNSW-NB15. [P2, logical p. 7, Results, EV-7af1cf26-008] [P2, logical p. 10, Conclusion, EV-7af1cf26-010] `CLM-7af1cf26-016`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Limitations: “Limitations Only binary classification is evaluated.” [P2, logical p. 9, Limitations, EV-7af1cf26-012] [P2, logical p. 6, Experimental Setup, EV-7af1cf26-007] `CLM-7af1cf26-017`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research gaps: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” [P2, logical p. 6, Experimental Setup, EV-7af1cf26-007] [P2, logical p. 7, Results, EV-7af1cf26-008] `CLM-7af1cf26-018`

## 7. Interpretation and analysis (AI-generated — not published findings)

Draft comparison summary

- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “Experimental Setup Experiments run on a workstation with one NVIDIA GPU, 32 GB of RAM and Python 3.11.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017.
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research objective: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.”

No interpretive claim was approved. All statements above are restatements of reported results.


## 8. Methodological differences

- **Dataset** differs across papers: P1 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured … P2 — Synthetic Study B — LSTM Sequence Model for Intrusion Detection evaluates on UNSW-NB15: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.”

- **Methodology** differs across papers: P1 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” P2 — Synthetic Study B — LSTM Sequence Model for Intrusion Detection uses LSTM: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.”

- **Experimental setup** differs across papers: P1 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “Experimental Setup Experiments run on a workstation with one NVIDIA GPU, 32 GB of RAM and Python 3.11.” P2 — Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Experimental setup: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.”

- **Comparability** (evaluation_metrics) — not directly comparable: Different evaluation metrics are reported (accuracy, precision), so the values measure different things.

- **Comparability** (reported_results) — not directly comparable: Different evaluation metrics are reported (F1-score, accuracy, precision, recall), so the values measure different things.

## 9. Reported experimental results

| Paper | Metric | Value | Unit | Dataset | Evaluation context | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | accuracy | 98 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-7af1cf26-001] |
| P1 | precision | 97.4 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-7af1cf26-001] |
| P1 | F1-score | 97.1 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-7af1cf26-001] |
| P2 | accuracy | 99 | % | UNSW-NB15 | ## 6. Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split. Multi-class r… | [P2, logical p. 7, Results, EV-7af1cf26-008] |
| P2 | precision | 98.6 | % | UNSW-NB15 | ## 6. Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split. Multi-class r… | [P2, logical p. 7, Results, EV-7af1cf26-008] |
| P2 | recall | 98.2 | % | UNSW-NB15 | ## 6. Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split. Multi-class r… | [P2, logical p. 7, Results, EV-7af1cf26-008] |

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
- Evidence limitation: Dimensions without retrieved evidence: Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection: Research objective, Algorithms / models, Research gaps; Synthetic Study B — LSTM Sequence Model for Intrusion Detection: Research objective, Algorithms / models, Research gaps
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
| EV-7af1cf26-001 | P1 | 7 | Results | 0.625 | paper-29ffb7b84c63-p7-c0 |
| EV-7af1cf26-002 | P1 | 9 | Limitations | 0.450 | paper-29ffb7b84c63-p9-c0 |
| EV-7af1cf26-003 | P1 | 6 | Experimental Setup | 0.368 | paper-29ffb7b84c63-p6-c0 |
| EV-7af1cf26-004 | P1 | 5 | Dataset | 0.335 | paper-29ffb7b84c63-p5-c0 |
| EV-7af1cf26-005 | P1 | 4 | Methodology | 0.327 | paper-29ffb7b84c63-p4-c0 |
| EV-7af1cf26-006 | P1 | 2 | Abstract | 0.299 | paper-29ffb7b84c63-p2-c0 |
| EV-7af1cf26-007 | P2 | 6 | Experimental Setup | 0.548 | paper-c81c7165c335-p6-c0 |
| EV-7af1cf26-008 | P2 | 7 | Results | 0.501 | paper-c81c7165c335-p7-c0 |
| EV-7af1cf26-009 | P2 | 5 | Dataset | 0.414 | paper-c81c7165c335-p5-c0 |
| EV-7af1cf26-010 | P2 | 10 | Conclusion | 0.417 | paper-c81c7165c335-p10-c0 |
| EV-7af1cf26-011 | P2 | 4 | Methodology | 0.408 | paper-c81c7165c335-p4-c0 |
| EV-7af1cf26-012 | P2 | 9 | Limitations | 0.368 | paper-c81c7165c335-p9-c0 |

## 17. Verification audit summary

| Verification status | Claims |
| --- | --- |
| VERIFIED | 18 |
| PARTIALLY SUPPORTED | 0 |
| UNSUPPORTED | 0 |
| CONTRADICTORY | 0 |
| NOT COMPARABLE | 0 |
| HUMAN REVIEW REQUIRED | 0 |

**Deterministic checks executed:** citation_resolution, numeric_presence, page_reference, support_overlap.
**Final citation integrity check:** passed (0 citations resolved).

Run metadata: provider `deterministic offline engine (no LLM)`, embeddings `sentence-transformers`, revision cycles `1`, retrieval attempts `1`, started `2026-12-07T12:13:20+00:00`.
