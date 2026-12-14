# ScholarLens AI — Research Comparison Report

*Generated 2026-12-07T12:13:19+00:00 · run `RUN-f66bd3257c` · provider: deterministic offline engine (no LLM) · embeddings: sentence-transformers · revisions: 0 · retrieval attempts: 3*


> **PROVISIONAL REPORT — human review unresolved.** This report contains only findings that passed verification, but at least one claim still requires a human decision. Unresolved claims are listed in Section 12 and Section 15 and must not be cited as established findings.

## 1. Executive summary

This report compares **3 research paper(s)** in response to the research question above. Retrieval produced 24 cited evidence passages; the Analysis Agent drafted 30 claims, of which **28 were verified**, 2 partially supported, 0 flagged as not directly comparable, 0 unsupported and 0 contradictory.

**Key verified findings**
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Research objective: “Fixture Year: 2023 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” ([P1, logical p. 1, EV-f66bd325-023])
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD uses autoencoder ensemble: “Methodology The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal traffic.” ([P1, logical p. 3, Methodology, EV-f66bd325-017])
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Algorithms / models: “Methodology The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal traffic.” ([P1, logical p. 3, Methodology, EV-f66bd325-017])
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD evaluates on NSL-KDD, KDD Cup 99: “Dataset We use NSL-KDD, which contains 125,973 training records and 22,544 test records.” ([P1, logical p. 4, Dataset, EV-f66bd325-024])
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Experimental setup: “Experimental Setup Training takes 20 minutes on a single GPU.” ([P1, logical p. 5, Experimental Setup, EV-f66bd325-020])

**This report is provisional**: missing or contradictory evidence was escalated for human review.

## 2. Research question

What F1-score and false positive rate does the proposed detection model achieve on the TON-IoT dataset?

## 3. Selected research papers

| # | Title | Authors | Year | Kind | Pages | Source |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD | F. Fixture, G. Fixture | 2023 | **CONTROLLED SYNTHETIC FIXTURE** | 9 | not available |
| P2 | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection | A. Fixture, B. Fixture | 2024 | **CONTROLLED SYNTHETIC FIXTURE** | 10 | not available |
| P3 | Synthetic Study B — LSTM Sequence Model for Intrusion Detection | C. Fixture, D. Fixture | 2024 | **CONTROLLED SYNTHETIC FIXTURE** | 10 | not available |

## 4. Comparison methodology

1. **Retrieval** — the Retrieval Agent planned dimension-specific queries and retrieved passages from each selected paper separately, avoiding one paper dominating the evidence set.
2. **Analysis** — the Analysis Agent restated reported methods, datasets, metrics and results, citing an evidence ID for every factual claim. Missing information is marked *Not reported in retrieved evidence*.
3. **Verification** — the Verification Agent independently resolved every citation, confirmed page references, checked that each number appears in the cited passage, assessed comparability of the experimental conditions and scanned for contradictions.
4. **Routing** — claims that failed verification were sent back for revision or escalated to human review; only verified or explicitly labelled statements enter this report.
5. **Bounded loops** — 0 revision cycle(s) and 3 retrieval attempt(s) were used (configured maximum three each).

## 5. Research comparison matrix

Cells marked *Not reported in retrieved evidence* are gaps in the indexed evidence, not values of zero.

| Dimension | P1 | P2 | P3 |
| --- | --- | --- | --- |
| Research objective | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Research objective: “Fixture Year: 2023 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must n… | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Introduction Intrusion detection remains a central problem for network operators.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and mus… |
| Proposed methodology | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD uses autoencoder ensemble: “Methodology The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal traffic.” | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection uses LSTM: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.” |
| Algorithms / models | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Algorithms / models: “Methodology The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal traffic.” | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Algorithms / models: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.” |
| Dataset | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD evaluates on NSL-KDD, KDD Cup 99: “Dataset We use NSL-KDD, which contains 125,973 training records and 22,544 test records.” | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection evaluates on UNSW-NB15: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.” |
| Experimental setup | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Experimental setup: “Experimental Setup Training takes 20 minutes on a single GPU.” | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Experimental setup: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” |
| Evaluation metrics | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Evaluation metrics: “Results The autoencoder reports an accuracy of 87.5 percent and a detection rate of 92.1 percent with a false positive rate of 4.3 percent on the NSL-KDD test set.” | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-… | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Evaluation metrics: “Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split.” |
| Reported results | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD reports detection rate = 92.1% on NSL-KDD; accuracy = 87.5% on NSL-KDD; false positive rate = 4.3% on NSL-KDD. | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017. | Synthetic Study B — LSTM Sequence Model for Intrusion Detection reports accuracy = 99% on UNSW-NB15; precision = 98.6% on UNSW-NB15; recall = 98.2% on UNSW-NB15. |
| Limitations | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Limitations: “Limitations NSL-KDD is an older benchmark derived from KDD Cup 99 and may not represent modern traffic.” | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.” | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Limitations: “Limitations Only binary classification is evaluated.” |
| Research gaps | Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Research gaps: “Fixture Year: 2023 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never … | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper… | Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must nev… |

## 6. Published findings (as reported in the cited papers)

- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Research objective: “Fixture Year: 2023 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” [P1, logical p. 1, EV-f66bd325-023] [P1, logical p. 3, Methodology, EV-f66bd325-017] `CLM-f66bd325-001`
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD uses autoencoder ensemble: “Methodology The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal traffic.” [P1, logical p. 3, Methodology, EV-f66bd325-017] [P1, logical p. 6, Results, EV-f66bd325-018] `CLM-f66bd325-002`
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Algorithms / models: “Methodology The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal traffic.” [P1, logical p. 3, Methodology, EV-f66bd325-017] [P1, logical p. 6, Results, EV-f66bd325-018] `CLM-f66bd325-003`
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD evaluates on NSL-KDD, KDD Cup 99: “Dataset We use NSL-KDD, which contains 125,973 training records and 22,544 test records.” [P1, logical p. 4, Dataset, EV-f66bd325-024] [P1, logical p. 8, Limitations, EV-f66bd325-022] `CLM-f66bd325-004`
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Experimental setup: “Experimental Setup Training takes 20 minutes on a single GPU.” [P1, logical p. 5, Experimental Setup, EV-f66bd325-020] [P1, logical p. 6, Results, EV-f66bd325-018] `CLM-f66bd325-005`
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Evaluation metrics: “Results The autoencoder reports an accuracy of 87.5 percent and a detection rate of 92.1 percent with a false positive rate of 4.3 percent on the NSL-KDD test set.” [P1, logical p. 6, Results, EV-f66bd325-018] [P1, logical p. 5, Experimental Setup, EV-f66bd325-020] `CLM-f66bd325-006`
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD reports detection rate = 92.1% on NSL-KDD; accuracy = 87.5% on NSL-KDD; false positive rate = 4.3% on NSL-KDD. [P1, logical p. 6, Results, EV-f66bd325-018] [P1, logical p. 9, Conclusion, EV-f66bd325-019] `CLM-f66bd325-007`
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Limitations: “Limitations NSL-KDD is an older benchmark derived from KDD Cup 99 and may not represent modern traffic.” [P1, logical p. 8, Limitations, EV-f66bd325-022] [P1, logical p. 3, Methodology, EV-f66bd325-017] `CLM-f66bd325-008`
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Research gaps: “Fixture Year: 2023 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” [P1, logical p. 1, EV-f66bd325-023] [P1, logical p. 3, Methodology, EV-f66bd325-017] `CLM-f66bd325-009`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Introduction Intrusion detection remains a central problem for network operators.” [P2, logical p. 3, Introduction, EV-f66bd325-004] [P2, logical p. 1, EV-f66bd325-006] `CLM-f66bd325-010`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” [P2, logical p. 4, Methodology, EV-f66bd325-005] [P2, logical p. 7, Results, EV-f66bd325-001] `CLM-f66bd325-011`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.” [P2, logical p. 2, Abstract, EV-f66bd325-002] [P2, logical p. 4, Methodology, EV-f66bd325-005] `CLM-f66bd325-012`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” [P2, logical p. 5, Dataset, EV-f66bd325-003] [P2, logical p. 9, Limitations, EV-f66bd325-007] `CLM-f66bd325-013`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” [P2, logical p. 5, Dataset, EV-f66bd325-003] [P2, logical p. 9, Limitations, EV-f66bd325-007] `CLM-f66bd325-014`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” [P2, logical p. 7, Results, EV-f66bd325-001] [P2, logical p. 2, Abstract, EV-f66bd325-002] `CLM-f66bd325-015`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017. [P2, logical p. 7, Results, EV-f66bd325-001] [P2, logical p. 2, Abstract, EV-f66bd325-002] `CLM-f66bd325-016`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.” [P2, logical p. 9, Limitations, EV-f66bd325-007] [P2, logical p. 7, Results, EV-f66bd325-001] `CLM-f66bd325-017`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” [P2, logical p. 1, EV-f66bd325-006] [P2, logical p. 7, Results, EV-f66bd325-001] `CLM-f66bd325-018`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” [P3, logical p. 1, EV-f66bd325-015] [P3, logical p. 10, Conclusion, EV-f66bd325-009] `CLM-f66bd325-019`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection uses LSTM: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.” [P3, logical p. 4, Methodology, EV-f66bd325-013] [P3, logical p. 1, EV-f66bd325-015] `CLM-f66bd325-020`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Algorithms / models: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.” [P3, logical p. 4, Methodology, EV-f66bd325-013] [P3, logical p. 2, Abstract, EV-f66bd325-016] `CLM-f66bd325-021`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection evaluates on UNSW-NB15: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.” [P3, logical p. 5, Dataset, EV-f66bd325-012] [P3, logical p. 6, Experimental Setup, EV-f66bd325-011] `CLM-f66bd325-022`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Experimental setup: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.” [P3, logical p. 6, Experimental Setup, EV-f66bd325-011] [P3, logical p. 4, Methodology, EV-f66bd325-013] `CLM-f66bd325-023`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Evaluation metrics: “Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split.” [P3, logical p. 7, Results, EV-f66bd325-010] [P3, logical p. 10, Conclusion, EV-f66bd325-009] `CLM-f66bd325-024`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection reports accuracy = 99% on UNSW-NB15; precision = 98.6% on UNSW-NB15; recall = 98.2% on UNSW-NB15. [P3, logical p. 10, Conclusion, EV-f66bd325-009] [P3, logical p. 7, Results, EV-f66bd325-010] `CLM-f66bd325-025`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Limitations: “Limitations Only binary classification is evaluated.” [P3, logical p. 9, Limitations, EV-f66bd325-014] [P3, logical p. 10, Conclusion, EV-f66bd325-009] `CLM-f66bd325-026`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.” [P3, logical p. 1, EV-f66bd325-015] [P3, logical p. 10, Conclusion, EV-f66bd325-009] `CLM-f66bd325-027`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection reports accuracy 99% on UNSW-NB15, while Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy 98% on CIC-IDS2017. A direct comparison is not valid because results were obtained on different datasets (CIC-IDS2017, NSL-KDD, UNSW-NB15), so a higher value does not establish a better method. *(partially supported)* [P3, logical p. 7, Results, EV-f66bd325-010] [P2, logical p. 7, Results, EV-f66bd325-001] `CLM-f66bd325-028`
- Synthetic Study B — LSTM Sequence Model for Intrusion Detection reports precision 98.6% on UNSW-NB15, while Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports precision 97.4% on CIC-IDS2017. A direct comparison is not valid because results were obtained on different datasets (CIC-IDS2017, UNSW-NB15), so a higher value does not establish a better method. *(partially supported)* [P3, logical p. 7, Results, EV-f66bd325-010] [P2, logical p. 7, Results, EV-f66bd325-001] `CLM-f66bd325-029`

## 7. Interpretation and analysis (AI-generated — not published findings)

Draft comparison summary

- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Research objective: “Fixture Year: 2023 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.”
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD uses autoencoder ensemble: “Methodology The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal traffic.”
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Algorithms / models: “Methodology The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal traffic.”
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD evaluates on NSL-KDD, KDD Cup 99: “Dataset We use NSL-KDD, which contains 125,973 training records and 22,544 test records.”
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Experimental setup: “Experimental Setup Training takes 20 minutes on a single GPU.”
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Evaluation metrics: “Results The autoencoder reports an accuracy of 87.5 percent and a detection rate of 92.1 percent with a false positive rate of 4.3 percent on the NSL-KDD test set.”
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD reports detection rate = 92.1% on NSL-KDD; accuracy = 87.5% on NSL-KDD; false positive rate = 4.3% on NSL-KDD.
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Limitations: “Limitations NSL-KDD is an older benchmark derived from KDD Cup 99 and may not represent modern traffic.”
- Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Research gaps: “Fixture Year: 2023 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Introduction Intrusion detection remains a central problem for network operators.”

- Interpretation (not a published finding): the reported values above restate each paper's own experimental results. They do not by themselves establish that one method is better than another, because dataset, protocol and metric definitions may differ. [P3, logical p. 7, Results, EV-f66bd325-010] [P2, logical p. 7, Results, EV-f66bd325-001] `CLM-f66bd325-030`

## 8. Methodological differences

- **Dataset** differs across papers: P1 — Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD evaluates on NSL-KDD, KDD Cup 99: “Dataset We use NSL-KDD, which contains 125,973 training records and 22,544 test records.” P2 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured … P3 — Synthetic Study B — LSTM Sequence Model for Intrusion Detection evaluates on UNSW-NB15: “Dataset Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.”

- **Methodology** differs across papers: P1 — Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD uses autoencoder ensemble: “Methodology The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal traffic.” P2 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Methodology We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense classification head.” P3 — Synthetic Study B — LSTM Sequence Model for Intrusion Detection uses LSTM: “Methodology The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer.”

- **Experimental setup** differs across papers: P1 — Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD — Experimental setup: “Experimental Setup Training takes 20 minutes on a single GPU.” P2 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” P3 — Synthetic Study B — LSTM Sequence Model for Intrusion Detection — Experimental setup: “Experimental Setup The dataset is split into 70 percent training and 30 percent testing with stratified sampling.”

- **Comparability** (evaluation_metrics) — not directly comparable: Different evaluation metrics are reported (accuracy, detection rate, precision), so the values measure different things.

- **Comparability** (reported_results) — not directly comparable: Different evaluation metrics are reported (F1-score, accuracy, detection rate, false positive rate, precision, recall), so the values measure different things.

## 9. Reported experimental results

| Paper | Metric | Value | Unit | Dataset | Evaluation context | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | detection rate | 92.1 | % | NSL-KDD | ## 5. Results The autoencoder reports an accuracy of 87.5 percent and a detection rate of 92.1 percent with a false positive rate of 4.3 percent on the NSL-KDD… | [P1, logical p. 6, Results, EV-f66bd325-018] |
| P1 | accuracy | 87.5 | % | NSL-KDD | ## 5. Results The autoencoder reports an accuracy of 87.5 percent and a detection rate of 92.1 percent with a false positive rate of 4.3 percent on the NSL-KDD… | [P1, logical p. 6, Results, EV-f66bd325-018] |
| P1 | false positive rate | 4.3 | % | NSL-KDD | ## 5. Results The autoencoder reports an accuracy of 87.5 percent and a detection rate of 92.1 percent with a false positive rate of 4.3 percent on the NSL-KDD… | [P1, logical p. 6, Results, EV-f66bd325-018] |
| P2 | accuracy | 98 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P2, logical p. 7, Results, EV-f66bd325-001] |
| P2 | precision | 97.4 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P2, logical p. 7, Results, EV-f66bd325-001] |
| P2 | F1-score | 97.1 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P2, logical p. 7, Results, EV-f66bd325-001] |
| P3 | accuracy | 99 | % | UNSW-NB15 | ## 6. Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split. Multi-class r… | [P3, logical p. 7, Results, EV-f66bd325-010] |
| P3 | precision | 98.6 | % | UNSW-NB15 | ## 6. Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split. Multi-class r… | [P3, logical p. 7, Results, EV-f66bd325-010] |
| P3 | recall | 98.2 | % | UNSW-NB15 | ## 6. Results The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the UNSW-NB15 test split. Multi-class r… | [P3, logical p. 7, Results, EV-f66bd325-010] |
| P3 | accuracy | 98 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P2, logical p. 7, Results, EV-f66bd325-001] |
| P3 | precision | 97.4 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P2, logical p. 7, Results, EV-f66bd325-001] |

## 10. Comparability assessment

| Dimension | Classification | Reason |
| --- | --- | --- |
| evaluation_metrics | Not directly comparable | Different evaluation metrics are reported (accuracy, detection rate, precision), so the values measure different things. |
| reported_results | Not directly comparable | Different evaluation metrics are reported (F1-score, accuracy, detection rate, false positive rate, precision, recall), so the values measure different things. |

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
- Evidence limitation: No retrieved passage mentions the dataset(s) named in the question: TON-IoT. No result was invented for them.
- **This run includes controlled synthetic fixtures.** They are labelled and must not be cited as published research.

## 14. Human review status

No human review was required for this run; all included claims passed verification.

## 15. Conclusion

Across the 3 selected papers, 29 verified published finding(s) are reported in Section 6 and their sources are listed in Section 16. Because the reported results were produced under different experimental conditions, this report does not rank the methods; it reports what each paper states and flags the differences.

## 16. References and citations

**Papers**

- [P1] Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD. F. Fixture, G. Fixture. 2023. 
  - ⚠ Controlled synthetic fixture created for verification testing — not published research.
- [P2] Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection. A. Fixture, B. Fixture. 2024. 
  - ⚠ Controlled synthetic fixture created for verification testing — not published research.
- [P3] Synthetic Study B — LSTM Sequence Model for Intrusion Detection. C. Fixture, D. Fixture. 2024. 
  - ⚠ Controlled synthetic fixture created for verification testing — not published research.

**Evidence passages**

| Evidence | Paper | PDF page | Section | Retrieval score | Chunk |
| --- | --- | --- | --- | --- | --- |
| EV-f66bd325-001 | P2 | 7 | Results | 0.522 | paper-29ffb7b84c63-p7-c0 |
| EV-f66bd325-002 | P2 | 2 | Abstract | 0.359 | paper-29ffb7b84c63-p2-c0 |
| EV-f66bd325-003 | P2 | 5 | Dataset | 0.340 | paper-29ffb7b84c63-p5-c0 |
| EV-f66bd325-004 | P2 | 3 | Introduction | 0.317 | paper-29ffb7b84c63-p3-c0 |
| EV-f66bd325-005 | P2 | 4 | Methodology | 0.313 | paper-29ffb7b84c63-p4-c0 |
| EV-f66bd325-006 | P2 | 1 | not detected | 0.312 | paper-29ffb7b84c63-p1-c0 |
| EV-f66bd325-007 | P2 | 9 | Limitations | 0.297 | paper-29ffb7b84c63-p9-c0 |
| EV-f66bd325-008 | P2 | 10 | Conclusion | 0.290 | paper-29ffb7b84c63-p10-c0 |
| EV-f66bd325-009 | P3 | 10 | Conclusion | 0.475 | paper-c81c7165c335-p10-c0 |
| EV-f66bd325-010 | P3 | 7 | Results | 0.469 | paper-c81c7165c335-p7-c0 |
| EV-f66bd325-011 | P3 | 6 | Experimental Setup | 0.469 | paper-c81c7165c335-p6-c0 |
| EV-f66bd325-012 | P3 | 5 | Dataset | 0.452 | paper-c81c7165c335-p5-c0 |
| EV-f66bd325-013 | P3 | 4 | Methodology | 0.435 | paper-c81c7165c335-p4-c0 |
| EV-f66bd325-014 | P3 | 9 | Limitations | 0.423 | paper-c81c7165c335-p9-c0 |
| EV-f66bd325-015 | P3 | 1 | not detected | 0.362 | paper-c81c7165c335-p1-c0 |
| EV-f66bd325-016 | P3 | 2 | Abstract | 0.337 | paper-c81c7165c335-p2-c0 |
| EV-f66bd325-017 | P1 | 3 | Methodology | 0.463 | paper-1f82313bcc80-p3-c0 |
| EV-f66bd325-018 | P1 | 6 | Results | 0.403 | paper-1f82313bcc80-p6-c0 |
| EV-f66bd325-019 | P1 | 9 | Conclusion | 0.381 | paper-1f82313bcc80-p9-c0 |
| EV-f66bd325-020 | P1 | 5 | Experimental Setup | 0.375 | paper-1f82313bcc80-p5-c0 |
| EV-f66bd325-021 | P1 | 7 | Discussion | 0.343 | paper-1f82313bcc80-p7-c0 |
| EV-f66bd325-022 | P1 | 8 | Limitations | 0.319 | paper-1f82313bcc80-p8-c0 |
| EV-f66bd325-023 | P1 | 1 | not detected | 0.319 | paper-1f82313bcc80-p1-c0 |
| EV-f66bd325-024 | P1 | 4 | Dataset | 0.313 | paper-1f82313bcc80-p4-c0 |

## 17. Verification audit summary

| Verification status | Claims |
| --- | --- |
| VERIFIED | 28 |
| PARTIALLY SUPPORTED | 2 |
| UNSUPPORTED | 0 |
| CONTRADICTORY | 0 |
| NOT COMPARABLE | 0 |
| HUMAN REVIEW REQUIRED | 0 |

**Deterministic checks executed:** citation_resolution, interpretation_label, numeric_presence, page_reference, support_overlap.
**Final citation integrity check:** passed (0 citations resolved).

Run metadata: provider `deterministic offline engine (no LLM)`, embeddings `sentence-transformers`, revision cycles `0`, retrieval attempts `3`, started `2026-12-07T12:13:17+00:00`.
