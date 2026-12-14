# ScholarLens AI — Research Comparison Report

*Generated 2026-12-07T12:13:20+00:00 · run `RUN-756336ff62` · provider: deterministic offline engine (no LLM) · embeddings: sentence-transformers · revisions: 0 · retrieval attempts: 1*


> **PROVISIONAL REPORT — human review unresolved.** This report contains only findings that passed verification, but at least one claim still requires a human decision. Unresolved claims are listed in Section 12 and Section 15 and must not be cited as established findings.

## 1. Executive summary

This report compares **2 research paper(s)** in response to the research question above. Retrieval produced 10 cited evidence passages; the Analysis Agent drafted 21 claims, of which **18 were verified**, 0 partially supported, 0 flagged as not directly comparable, 1 unsupported and 2 contradictory.

**Key verified findings**
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” ([P1, logical p. 7, Results, EV-756336ff-001])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” ([P1, logical p. 7, Results, EV-756336ff-001])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.” ([P1, logical p. 2, Abstract, EV-756336ff-004])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” ([P1, logical p. 5, Dataset, EV-756336ff-003])
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” ([P1, logical p. 5, Dataset, EV-756336ff-003])

Not all drafted claims could be verified. Rejected statements are preserved with their rejection reasons in Section 11; they are not part of the findings above.
**This report is provisional**: missing or contradictory evidence was escalated for human review.

## 2. Research question

Compare the reported accuracy of the selected studies on CIC-IDS2017.

## 3. Selected research papers

| # | Title | Authors | Year | Kind | Pages | Source |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection | A. Fixture, B. Fixture | 2024 | **CONTROLLED SYNTHETIC FIXTURE** | 10 | not available |
| P2 | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 | E. Fixture | 2024 | **CONTROLLED SYNTHETIC FIXTURE** | 9 | not available |

## 4. Comparison methodology

1. **Retrieval** — the Retrieval Agent planned dimension-specific queries and retrieved passages from each selected paper separately, avoiding one paper dominating the evidence set.
2. **Analysis** — the Analysis Agent restated reported methods, datasets, metrics and results, citing an evidence ID for every factual claim. Missing information is marked *Not reported in retrieved evidence*.
3. **Verification** — the Verification Agent independently resolved every citation, confirmed page references, checked that each number appears in the cited passage, assessed comparability of the experimental conditions and scanned for contradictions.
4. **Routing** — claims that failed verification were sent back for revision or escalated to human review; only verified or explicitly labelled statements enter this report.
5. **Bounded loops** — 0 revision cycle(s) and 1 retrieval attempt(s) were used (configured maximum three each).

## 5. Research comparison matrix

Cells marked *Not reported in retrieved evidence* are gaps in the indexed evidence, not values of zero.

| Dimension | P1 | P2 |
| --- | --- | --- |
| Research objective | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-… | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must neve… |
| Proposed methodology | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test… | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 uses random forest: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for binary attack detection.” |
| Algorithms / models | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.” | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Algorithms / models: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for binary attack detection… |
| Dataset | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 evaluates on CIC-IDS2017: “Dataset The experiments use the CIC-IDS2017 dataset with 2,401,553 flows after cleaning, split 80/20 into training and test data.” |
| Experimental setup | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Experimental setup: “Dataset The experiments use the CIC-IDS2017 dataset with 2,401,553 flows after cleaning, split 80/20 into training and test data.” |
| Evaluation metrics | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-… | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Evaluation metrics: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for binary attack detection.” |
| Reported results | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017. | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 reports precision = 92.7% on CIC-IDS2017; accuracy = 91.2% on CIC-IDS2017; recall = 88.4% on CIC-IDS2017. |
| Limitations | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.” | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Limitations: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for binary attack detection.” |
| Research gaps | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS20… | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be … |

## 6. Published findings (as reported in the cited papers)

- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” [P1, logical p. 7, Results, EV-756336ff-001] [P1, logical p. 10, Conclusion, EV-756336ff-002] `CLM-756336ff-001`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” [P1, logical p. 7, Results, EV-756336ff-001] [P1, logical p. 2, Abstract, EV-756336ff-004] `CLM-756336ff-002`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.” [P1, logical p. 2, Abstract, EV-756336ff-004] [P1, logical p. 5, Dataset, EV-756336ff-003] `CLM-756336ff-003`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.” [P1, logical p. 5, Dataset, EV-756336ff-003] [P1, logical p. 9, Limitations, EV-756336ff-005] `CLM-756336ff-004`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” [P1, logical p. 5, Dataset, EV-756336ff-003] [P1, logical p. 9, Limitations, EV-756336ff-005] `CLM-756336ff-005`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017. [P1, logical p. 7, Results, EV-756336ff-001] [P1, logical p. 2, Abstract, EV-756336ff-004] `CLM-756336ff-007`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.” [P1, logical p. 9, Limitations, EV-756336ff-005] [P1, logical p. 7, Results, EV-756336ff-001] `CLM-756336ff-008`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.” [P1, logical p. 7, Results, EV-756336ff-001] [P1, logical p. 10, Conclusion, EV-756336ff-002] `CLM-756336ff-009`
- Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one. > It deliberately reports an accuracy that conflicts with Synthetic Study A on the same dataset and metric, > in order to demonstrate contradiction handling.” [P2, logical p. 1, EV-756336ff-009] [P2, logical p. 6, Results, EV-756336ff-006] `CLM-756336ff-010`
- Synthetic Study C — Random Forest Baseline on CIC-IDS2017 uses random forest: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for binary attack detection.” [P2, logical p. 6, Results, EV-756336ff-006] [P2, logical p. 9, Conclusion, EV-756336ff-007] `CLM-756336ff-011`
- Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Algorithms / models: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for binary attack detection.” [P2, logical p. 6, Results, EV-756336ff-006] [P2, logical p. 9, Conclusion, EV-756336ff-007] `CLM-756336ff-012`
- Synthetic Study C — Random Forest Baseline on CIC-IDS2017 evaluates on CIC-IDS2017: “Dataset The experiments use the CIC-IDS2017 dataset with 2,401,553 flows after cleaning, split 80/20 into training and test data.” [P2, logical p. 4, Dataset, EV-756336ff-010] [P2, logical p. 1, EV-756336ff-009] `CLM-756336ff-013`
- Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Experimental setup: “Dataset The experiments use the CIC-IDS2017 dataset with 2,401,553 flows after cleaning, split 80/20 into training and test data.” [P2, logical p. 4, Dataset, EV-756336ff-010] [P2, logical p. 6, Results, EV-756336ff-006] `CLM-756336ff-014`
- Synthetic Study C — Random Forest Baseline on CIC-IDS2017 reports precision = 92.7% on CIC-IDS2017; accuracy = 91.2% on CIC-IDS2017; recall = 88.4% on CIC-IDS2017. [P2, logical p. 6, Results, EV-756336ff-006] [P2, logical p. 2, Abstract, EV-756336ff-008] `CLM-756336ff-016`
- Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Limitations: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for binary attack detection.” [P2, logical p. 6, Results, EV-756336ff-006] [P2, logical p. 9, Conclusion, EV-756336ff-007] `CLM-756336ff-017`
- Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Research gaps: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one. > It deliberately reports an accuracy that conflicts with Synthetic Study A on the same dataset and metric, > in order to demonstrate contradiction handling.” [P2, logical p. 1, EV-756336ff-009] [P2, logical p. 6, Results, EV-756336ff-006] `CLM-756336ff-018`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy 98% on CIC-IDS2017, while Synthetic Study C — Random Forest Baseline on CIC-IDS2017 reports accuracy 91.2% on CIC-IDS2017. Both values refer to the same dataset and metric. [P1, logical p. 7, Results, EV-756336ff-001] [P2, logical p. 6, Results, EV-756336ff-006] `CLM-756336ff-019`
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports precision 97.4% on CIC-IDS2017, while Synthetic Study C — Random Forest Baseline on CIC-IDS2017 reports precision 92.7% on CIC-IDS2017. Both values refer to the same dataset and metric. [P1, logical p. 7, Results, EV-756336ff-001] [P2, logical p. 6, Results, EV-756336ff-006] `CLM-756336ff-020`

## 7. Interpretation and analysis (AI-generated — not published findings)

Draft comparison summary

- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research objective: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Algorithms / models: “Abstract We evaluate a one-dimensional convolutional neural network for network intrusion detection on the CIC-IDS2017 dataset.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured over five days.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection reports accuracy = 98% on CIC-IDS2017; precision = 97.4% on CIC-IDS2017; F1-score = 97.1% on CIC-IDS2017.
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Limitations: “Limitations Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.”
- Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Research gaps: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Research objective: “Fixture Year: 2024 > **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing. > It is **not** a published research paper and must never be cited as one. > It deliberately reports an accuracy that conflicts with Synthetic Study A on the same dataset and metric, > in order to demonstrate contradiction handling.”

No interpretive claim was approved. All statements above are restatements of reported results.


## 8. Methodological differences

- **Dataset** differs across papers: P1 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection evaluates on CIC-IDS2017: “Dataset All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured … P2 — Synthetic Study C — Random Forest Baseline on CIC-IDS2017 evaluates on CIC-IDS2017: “Dataset The experiments use the CIC-IDS2017 dataset with 2,401,553 flows after cleaning, split 80/20 into training and test data.”

- **Methodology** differs across papers: P1 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection uses CNN: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score… P2 — Synthetic Study C — Random Forest Baseline on CIC-IDS2017 uses random forest: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.…

- **Experimental setup** differs across papers: P1 — Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Experimental setup: “The data is split into 80 percent training and 20 percent testing.” P2 — Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Experimental setup: “Dataset The experiments use the CIC-IDS2017 dataset with 2,401,553 flows after cleaning, split 80/20 into training and test data.”

- **Comparability** (evaluation_metrics) — not directly comparable: Different evaluation metrics are reported (accuracy, precision), so the values measure different things.

- **Comparability** (reported_results) — not directly comparable: Different evaluation metrics are reported (F1-score, accuracy, precision, recall), so the values measure different things.

## 9. Reported experimental results

| Paper | Metric | Value | Unit | Dataset | Evaluation context | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | accuracy | 98 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-756336ff-001] |
| P1 | precision | 97.4 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-756336ff-001] |
| P1 | F1-score | 97.1 | % | CIC-IDS2017 | ## 6. Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on th… | [P1, logical p. 7, Results, EV-756336ff-001] |
| P2 | precision | 92.7 | % | CIC-IDS2017 | ## 5. Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for… | [P2, logical p. 6, Results, EV-756336ff-006] |
| P2 | accuracy | 91.2 | % | CIC-IDS2017 | ## 5. Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for… | [P2, logical p. 6, Results, EV-756336ff-006] |
| P2 | recall | 88.4 | % | CIC-IDS2017 | ## 5. Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for… | [P2, logical p. 6, Results, EV-756336ff-006] |
| P1 | accuracy | 91.2 | % | CIC-IDS2017 | ## 5. Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for… | [P2, logical p. 6, Results, EV-756336ff-006] |
| P1 | precision | 92.7 | % | CIC-IDS2017 | ## 5. Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for… | [P2, logical p. 6, Results, EV-756336ff-006] |

## 10. Comparability assessment

| Dimension | Classification | Reason |
| --- | --- | --- |
| evaluation_metrics | Not directly comparable | Different evaluation metrics are reported (accuracy, precision), so the values measure different things. |
| reported_results | Not directly comparable | Different evaluation metrics are reported (F1-score, accuracy, precision, recall), so the values measure different things. |

## 11. Contradictory or unsupported findings

**Contradictions detected (both sources preserved, neither chosen arbitrarily):**
- Conflicting accuracy values on cic-ids2017: 98 (paper-29ffb7b84c63), 91.2 (paper-cfb70275fb99) — evidence: [P1, logical p. 7, Results, EV-756336ff-001], [P2, logical p. 6, Results, EV-756336ff-006]
- Conflicting precision values on cic-ids2017: 97.4 (paper-29ffb7b84c63), 92.7 (paper-cfb70275fb99) — evidence: [P1, logical p. 7, Results, EV-756336ff-001], [P2, logical p. 6, Results, EV-756336ff-006]

**Claims that did not pass verification:**
- `CLM-756336ff-006` — **CONTRADICTORY** — Contradictory evidence detected under matching conditions: Conflicting accuracy values on cic-ids2017: 98 (paper-29ffb7b84c63), 91.2 (paper-cfb70275fb99). Both values are preserved; the system does not choose one arbitrarily.
  - Original statement: Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1 percent on the CIC-IDS2017 test split.”
- `CLM-756336ff-015` — **CONTRADICTORY** — Contradictory evidence detected under matching conditions: Conflicting accuracy values on cic-ids2017: 98 (paper-29ffb7b84c63), 91.2 (paper-cfb70275fb99). Both values are preserved; the system does not choose one arbitrarily.
  - Original statement: Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Evaluation metrics: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for binary attack detection.”
- `CLM-756336ff-021` — **UNSUPPORTED** — Interpretive claim has no meaningful connection to its cited passages (lexical support 4%).
  - Original statement: Interpretation (not a published finding): the reported values above restate each paper's own experimental results. They do not by themselves establish that one method is better than another, because dataset, protocol and metric definitions may differ.

## 12. Research gaps

No dimension was entirely missing from the retrieved evidence.

## 13. Limitations

- Findings are limited to the passages retrieved from the indexed documents; absence of evidence is not evidence of absence.
- Reported values are reproduced as stated by the authors; this system does not re-run experiments.
- Comparisons are only as reliable as the reported evaluation conditions (dataset, split, metric definition, class balance).
- Verification is rule-based plus (optionally) an LLM second opinion; it reduces but cannot eliminate the risk of misreading an author's intent.
- Embedding backend used for this run: sentence-transformers. Different backends change retrieval ranking.
- Evidence limitation: Dimensions without retrieved evidence: Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection: Research objective, Proposed methodology, Algorithms / models, Experimental setup, Research gaps
- **This run includes controlled synthetic fixtures.** They are labelled and must not be cited as published research.

## 14. Human review status

No human review was required for this run; all included claims passed verification.

## 15. Conclusion

Across the 2 selected papers, 18 verified published finding(s) are reported in Section 6 and their sources are listed in Section 16. Because the reported results were produced under different experimental conditions, this report does not rank the methods; it reports what each paper states and flags the differences.

## 16. References and citations

**Papers**

- [P1] Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection. A. Fixture, B. Fixture. 2024. 
  - ⚠ Controlled synthetic fixture created for verification testing — not published research.
- [P2] Synthetic Study C — Random Forest Baseline on CIC-IDS2017. E. Fixture. 2024. 
  - ⚠ Controlled synthetic fixture created for verification testing — not published research.

**Evidence passages**

| Evidence | Paper | PDF page | Section | Retrieval score | Chunk |
| --- | --- | --- | --- | --- | --- |
| EV-756336ff-001 | P1 | 7 | Results | 0.752 | paper-29ffb7b84c63-p7-c0 |
| EV-756336ff-002 | P1 | 10 | Conclusion | 0.605 | paper-29ffb7b84c63-p10-c0 |
| EV-756336ff-003 | P1 | 5 | Dataset | 0.587 | paper-29ffb7b84c63-p5-c0 |
| EV-756336ff-004 | P1 | 2 | Abstract | 0.584 | paper-29ffb7b84c63-p2-c0 |
| EV-756336ff-005 | P1 | 9 | Limitations | 0.574 | paper-29ffb7b84c63-p9-c0 |
| EV-756336ff-006 | P2 | 6 | Results | 0.736 | paper-cfb70275fb99-p6-c0 |
| EV-756336ff-007 | P2 | 9 | Conclusion | 0.735 | paper-cfb70275fb99-p9-c0 |
| EV-756336ff-008 | P2 | 2 | Abstract | 0.631 | paper-cfb70275fb99-p2-c0 |
| EV-756336ff-009 | P2 | 1 | not detected | 0.607 | paper-cfb70275fb99-p1-c0 |
| EV-756336ff-010 | P2 | 4 | Dataset | 0.594 | paper-cfb70275fb99-p4-c0 |

## 17. Verification audit summary

| Verification status | Claims |
| --- | --- |
| VERIFIED | 18 |
| PARTIALLY SUPPORTED | 0 |
| UNSUPPORTED | 1 |
| CONTRADICTORY | 2 |
| NOT COMPARABLE | 0 |
| HUMAN REVIEW REQUIRED | 0 |

**Deterministic checks executed:** citation_resolution, contradiction_detection, interpretation_label, numeric_presence, page_reference, support_overlap.
**Final citation integrity check:** passed (0 citations resolved).

**Claims rejected (with reasons):**

| Claim | Status | Reason | Original statement | Suggested correction |
| --- | --- | --- | --- | --- |
| CLM-756336ff-006 | CONTRADICTORY | Contradictory evidence detected under matching conditions: Conflicting accuracy values on cic-ids2017: 98 (paper-29ffb7b84c63), 91.2 (paper-cfb70275fb99). Both values are preserved; the system does not choose one arbitrarily. | Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection — Evaluation metrics: “Results The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent and an F1-score of 97.1… | — |
| CLM-756336ff-015 | CONTRADICTORY | Contradictory evidence detected under matching conditions: Conflicting accuracy values on cic-ids2017: 98 (paper-29ffb7b84c63), 91.2 (paper-cfb70275fb99). Both values are preserved; the system does not choose one arbitrarily. | Synthetic Study C — Random Forest Baseline on CIC-IDS2017 — Evaluation metrics: “Results On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7 percent and a recall of 88.4 percent for bina… | — |
| CLM-756336ff-021 | UNSUPPORTED | Interpretive claim has no meaningful connection to its cited passages (lexical support 4%). | Interpretation (not a published finding): the reported values above restate each paper's own experimental results. They do not by themselves establish that one method is better than another, because dataset, protocol and metric definitions… | — |

Run metadata: provider `deterministic offline engine (no LLM)`, embeddings `sentence-transformers`, revision cycles `0`, retrieval attempts `1`, started `2026-12-07T12:13:19+00:00`.
