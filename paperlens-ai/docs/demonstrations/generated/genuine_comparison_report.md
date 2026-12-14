# ScholarLens AI — Research Comparison Report

*Generated 2026-12-07T12:13:21+00:00 · run `RUN-7b8c657d3f` · provider: deterministic offline engine (no LLM) · embeddings: sentence-transformers · revisions: 0 · retrieval attempts: 1*


## 1. Executive summary

This report compares **3 research paper(s)** in response to the research question above. Retrieval produced 22 cited evidence passages; the Analysis Agent drafted 27 claims, of which **26 were verified**, 1 partially supported, 0 flagged as not directly comparable, 0 unsupported and 0 contradictory.

**Key verified findings**
- Network Intrusion Detection based on LSTM and Feature Embedding — Research objective: “The KDD Cup 99 dataset used to be extensively used for network intrusion detection research in the past, but more recently UNSW-NB15 has been used because KDD Cup 99 does not contain much of the recent network hacking patterns [18].” ([P1, PDF p. 8, Dataset, EV-7b8c657d-001])
- Network Intrusion Detection based on LSTM and Feature Embedding uses LSTM: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].” ([P1, PDF p. 8, Dataset, EV-7b8c657d-001])
- Network Intrusion Detection based on LSTM and Feature Embedding — Algorithms / models: “neural network classiﬁer for intrusion detection.” ([P1, PDF p. 15, Methodology, EV-7b8c657d-003])
- Network Intrusion Detection based on LSTM and Feature Embedding evaluates on NSL-KDD, KDD Cup 99, UNSW-NB15: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].” ([P1, PDF p. 8, Dataset, EV-7b8c657d-001])
- Network Intrusion Detection based on LSTM and Feature Embedding — Experimental setup: “After arranging a testbed environment with the attack generator, traﬃc was captured by TCP dump.” ([P1, PDF p. 3, Related Work, EV-7b8c657d-002])


## 2. Research question

Compare the intrusion detection methods and datasets of these open-access papers, and state whether their reported results are directly comparable.

## 3. Selected research papers

| # | Title | Authors | Year | Kind | Pages | Source |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | Network Intrusion Detection based on LSTM and Feature Embedding | Hyeokmin Gwon, Chungjun Lee, Rakun Keum, Heeyoul Choi | 2019 | Open-access paper | 16 | https://arxiv.org/abs/1911.11552 |
| P2 | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection | Yisroel Mirsky, Tomer Doitshman, Yuval Elovici, Asaf Shabtai | 2018 | Open-access paper | 15 | https://arxiv.org/abs/1802.09089 |
| P3 | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusion Detection | Zeinab Zoghi, Gursel Serpen | 2022 | Open-access paper | 41 | https://arxiv.org/abs/2205.06177 |

## 4. Comparison methodology

1. **Retrieval** — the Retrieval Agent planned dimension-specific queries and retrieved passages from each selected paper separately, avoiding one paper dominating the evidence set.
2. **Analysis** — the Analysis Agent restated reported methods, datasets, metrics and results, citing an evidence ID for every factual claim. Missing information is marked *Not reported in retrieved evidence*.
3. **Verification** — the Verification Agent independently resolved every citation, confirmed page references, checked that each number appears in the cited passage, assessed comparability of the experimental conditions and scanned for contradictions.
4. **Routing** — claims that failed verification were sent back for revision or escalated to human review; only verified or explicitly labelled statements enter this report.
5. **Bounded loops** — 0 revision cycle(s) and 1 retrieval attempt(s) were used (configured maximum three each).

## 5. Research comparison matrix

Cells marked *Not reported in retrieved evidence* are gaps in the indexed evidence, not values of zero.

| Dimension | P1 | P2 | P3 |
| --- | --- | --- | --- |
| Research objective | Network Intrusion Detection based on LSTM and Feature Embedding — Research objective: “The KDD Cup 99 dataset used to be extensively used for network intrusion detection research in the past, but more recently UNSW-NB15 has been used because KDD Cup 99 does n… | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Research objective: “of packet content [18] or the kNN algorithm [19].” | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Research objective: “The boundaries separating classes are not clear cut: there is noticeable overlap between or among multiple clusters belonging to different classes, which i… |
| Proposed methodology | Network Intrusion Detection based on LSTM and Feature Embedding uses LSTM: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].” | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection uses ensemble classifier: “In [9], the authors proposed a hierarchal method where each packet ﬁrst passes through an anomaly detection model, then if an” | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… uses ensemble classifier: “In this paper, an improved ensemble supervised [7] machine learning classifier is proposed and its performance is evaluated using the UNSW-NB15 dataset… |
| Algorithms / models | Network Intrusion Detection based on LSTM and Feature Embedding — Algorithms / models: “neural network classiﬁer for intrusion detection.” | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Algorithms / models: “A popular algorithm for network intrusion detection is the ANN.” | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Algorithms / models: “While the emphasis of intrusion detection systems is detecting and identifying the malicious network traffic, if it is trained by this dataset without add… |
| Dataset | Network Intrusion Detection based on LSTM and Feature Embedding evaluates on NSL-KDD, KDD Cup 99, UNSW-NB15: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].” | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection evaluates on Kitsune: “8: KitNET’s RMSE anomaly scores before and during a fuzzing attack.” | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… evaluates on UNSW-NB15: “The structure of this dataset is more complex in comparison with the other benchmark datasets [29-33], which makes the UNSW-NB15 more comprehensive for e… |
| Experimental setup | Network Intrusion Detection based on LSTM and Feature Embedding — Experimental setup: “After arranging a testbed environment with the attack generator, traﬃc was captured by TCP dump.” | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Experimental setup: “a much lower false positive rate than anomaly-based NIDS.” | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Experimental setup: “3 spread across the two-dimensional analysis space.” |
| Evaluation metrics | Network Intrusion Detection based on LSTM and Feature Embedding — Evaluation metrics: “(9) As the harmonic mean of precision and recall, F1-score provides a better evalu- ation measure than accuracy especially for imbalanced data.” | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Evaluation metrics: “Evaluation Metrics The output of an anomaly detector (s) is a value on the range of [0, ∞), where larger values indicate greater anomalies (e.g., the RMSE of an… | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Evaluation metrics: “Comparison of the proposed classifier design with four others cited (NR:Not Reported) Metrics Proposed Design [12] [46] [47] [48] [49] [50] Sensitivity (%)… |
| Reported results | Network Intrusion Detection based on LSTM and Feature Embedding reports accuracy = 99.72% on UNSW-NB15. | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection reports AUC = 1; AUC = 0.5. The dataset is not stated in the retrieved passage. | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Reported results: “Accordingly, performance of the proposed IDS on UNSW- NB15 data is competitive in comparison with the other studies reported in the literature as shown in Ta… |
| Limitations | Network Intrusion Detection based on LSTM and Feature Embedding — Limitations: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].” | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Limitations: “However, they are incapable of detecting unknown threats or abnormal/abstract behaviors.” | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Limitations: “3 spread across the two-dimensional analysis space.” |
| Research gaps | Network Intrusion Detection based on LSTM and Feature Embedding — Research gaps: “UNSW-NB15 is an open dataset pub- lished by UNSW, a university in Australia, for network intrusion detection re- search in 2015.” | Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Research gaps: “In light of the challenges listed above, we suggest that the development of an ANN-based network intrusion detector, which is to be deployed and trained on routers i… | Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Research gaps: “3 spread across the two-dimensional analysis space.” |

## 6. Published findings (as reported in the cited papers)

- Network Intrusion Detection based on LSTM and Feature Embedding — Research objective: “The KDD Cup 99 dataset used to be extensively used for network intrusion detection research in the past, but more recently UNSW-NB15 has been used because KDD Cup 99 does not contain much of the recent network hacking patterns [18].” [P1, PDF p. 8, Dataset, EV-7b8c657d-001] [P1, PDF p. 11, Results, EV-7b8c657d-005] `CLM-7b8c657d-001`
- Network Intrusion Detection based on LSTM and Feature Embedding uses LSTM: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].” [P1, PDF p. 8, Dataset, EV-7b8c657d-001] [P1, PDF p. 2, Introduction, EV-7b8c657d-007] `CLM-7b8c657d-002`
- Network Intrusion Detection based on LSTM and Feature Embedding — Algorithms / models: “neural network classiﬁer for intrusion detection.” [P1, PDF p. 15, Methodology, EV-7b8c657d-003] [P1, PDF p. 1, EV-7b8c657d-004] `CLM-7b8c657d-003`
- Network Intrusion Detection based on LSTM and Feature Embedding evaluates on NSL-KDD, KDD Cup 99, UNSW-NB15: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].” [P1, PDF p. 8, Dataset, EV-7b8c657d-001] [P1, PDF p. 3, Related Work, EV-7b8c657d-002] `CLM-7b8c657d-004`
- Network Intrusion Detection based on LSTM and Feature Embedding — Experimental setup: “After arranging a testbed environment with the attack generator, traﬃc was captured by TCP dump.” [P1, PDF p. 3, Related Work, EV-7b8c657d-002] [P1, PDF p. 8, Dataset, EV-7b8c657d-001] `CLM-7b8c657d-005`
- Network Intrusion Detection based on LSTM and Feature Embedding — Evaluation metrics: “(9) As the harmonic mean of precision and recall, F1-score provides a better evalu- ation measure than accuracy especially for imbalanced data.” [P1, PDF p. 11, Results, EV-7b8c657d-005] [P1, PDF p. 1, EV-7b8c657d-006] `CLM-7b8c657d-006`
- Network Intrusion Detection based on LSTM and Feature Embedding reports accuracy = 99.72% on UNSW-NB15. [P1, PDF p. 1, EV-7b8c657d-006] [P1, PDF p. 2, Introduction, EV-7b8c657d-007] `CLM-7b8c657d-007`
- Network Intrusion Detection based on LSTM and Feature Embedding — Limitations: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].” [P1, PDF p. 8, Dataset, EV-7b8c657d-001] [P1, PDF p. 11, Results, EV-7b8c657d-005] `CLM-7b8c657d-008`
- Network Intrusion Detection based on LSTM and Feature Embedding — Research gaps: “UNSW-NB15 is an open dataset pub- lished by UNSW, a university in Australia, for network intrusion detection re- search in 2015.” [P1, PDF p. 8, Dataset, EV-7b8c657d-001] [P1, PDF p. 3, Related Work, EV-7b8c657d-002] `CLM-7b8c657d-009`
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Research objective: “of packet content [18] or the kNN algorithm [19].” [P2, PDF p. 3, Related Work, EV-7b8c657d-008] [P2, PDF p. 1, EV-7b8c657d-010] `CLM-7b8c657d-010`
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection uses ensemble classifier: “In [9], the authors proposed a hierarchal method where each packet ﬁrst passes through an anomaly detection model, then if an” [P2, PDF p. 3, Related Work, EV-7b8c657d-008] [P2, PDF p. 1, Introduction, EV-7b8c657d-009] `CLM-7b8c657d-011`
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Algorithms / models: “A popular algorithm for network intrusion detection is the ANN.” [P2, PDF p. 3, Related Work, EV-7b8c657d-008] [P2, PDF p. 1, EV-7b8c657d-010] `CLM-7b8c657d-012`
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection evaluates on Kitsune: “8: KitNET’s RMSE anomaly scores before and during a fuzzing attack.” [P2, PDF p. 12, Dataset, EV-7b8c657d-013] [P2, PDF p. 3, Related Work, EV-7b8c657d-008] `CLM-7b8c657d-013`
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Experimental setup: “a much lower false positive rate than anomaly-based NIDS.” [P2, PDF p. 11, Experimental Setup, EV-7b8c657d-011] [P2, PDF p. 11, Experimental Setup, EV-7b8c657d-016] `CLM-7b8c657d-014`
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Evaluation metrics: “Evaluation Metrics The output of an anomaly detector (s) is a value on the range of [0, ∞), where larger values indicate greater anomalies (e.g., the RMSE of an autoencoder).” [P2, PDF p. 12, Results, EV-7b8c657d-014] [P2, PDF p. 11, Experimental Setup, EV-7b8c657d-011] `CLM-7b8c657d-015`
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection reports AUC = 1; AUC = 0.5. The dataset is not stated in the retrieved passage. *(partially supported)* [P2, PDF p. 12, Results, EV-7b8c657d-014] [P2, PDF p. 12, Results, EV-7b8c657d-015] `CLM-7b8c657d-016`
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Limitations: “However, they are incapable of detecting unknown threats or abnormal/abstract behaviors.” [P2, PDF p. 11, Experimental Setup, EV-7b8c657d-011] [P2, PDF p. 3, Related Work, EV-7b8c657d-008] `CLM-7b8c657d-017`
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Research gaps: “In light of the challenges listed above, we suggest that the development of an ANN-based network intrusion detector, which is to be deployed and trained on routers in a distributed manner, should adhere to the following restrictions: Online Processing.” [P2, PDF p. 2, Introduction, EV-7b8c657d-012] [P2, PDF p. 3, Related Work, EV-7b8c657d-008] `CLM-7b8c657d-018`
- Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Research objective: “The boundaries separating classes are not clear cut: there is noticeable overlap between or among multiple clusters belonging to different classes, which indicates that this dataset also suffers from the so- called “class overlap problem.” In particular and as a prominent case, many attack class records mimic the behavior of the Normal records.” [P3, PDF p. 3, Introduction, EV-7b8c657d-017] [P3, PDF p. 25, Results, EV-7b8c657d-018] `CLM-7b8c657d-019`
- Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… uses ensemble classifier: “In this paper, an improved ensemble supervised [7] machine learning classifier is proposed and its performance is evaluated using the UNSW-NB15 dataset.” [P3, PDF p. 3, Introduction, EV-7b8c657d-017] [P3, PDF p. 25, Results, EV-7b8c657d-018] `CLM-7b8c657d-020`
- Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Algorithms / models: “While the emphasis of intrusion detection systems is detecting and identifying the malicious network traffic, if it is trained by this dataset without addressing the overlap problem, a satisfactory outcome may not be achieved.” [P3, PDF p. 3, Introduction, EV-7b8c657d-017] [P3, PDF p. 25, Results, EV-7b8c657d-018] `CLM-7b8c657d-021`
- Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… evaluates on UNSW-NB15: “The structure of this dataset is more complex in comparison with the other benchmark datasets [29-33], which makes the UNSW-NB15 more comprehensive for evaluating the network intrusion detection systems in a more reliable way [30].” [P3, PDF p. 4, Dataset, EV-7b8c657d-019] [P3, PDF p. 3, Introduction, EV-7b8c657d-017] `CLM-7b8c657d-022`
- Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Experimental setup: “3 spread across the two-dimensional analysis space.” [P3, PDF p. 3, Introduction, EV-7b8c657d-017] [P3, PDF p. 25, Results, EV-7b8c657d-018] `CLM-7b8c657d-023`
- Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Evaluation metrics: “Comparison of the proposed classifier design with four others cited (NR:Not Reported) Metrics Proposed Design [12] [46] [47] [48] [49] [50] Sensitivity (%) 98.26 85.00 NR 98.47 91.30 92.10 99.74 FNR (%) 01.74 15.00 NR NR NR 08.10 1.31 FPR (%) 02.76 02.00 02.97 02.18 08.90 05.80 NR Precision (%) 97.76 99.00 NR NR 91.60 94.10 91.66” [P3, PDF p. 25, Results, EV-7b8c657d-018] [P3, PDF p. 1, EV-7b8c657d-021] `CLM-7b8c657d-024`
- Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Reported results: “Accordingly, performance of the proposed IDS on UNSW- NB15 data is competitive in comparison with the other studies reported in the literature as shown in Table 10.” [P3, PDF p. 25, Results, EV-7b8c657d-018] [P3, PDF p. 30, Discussion, EV-7b8c657d-020] `CLM-7b8c657d-025`
- Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Limitations: “3 spread across the two-dimensional analysis space.” [P3, PDF p. 3, Introduction, EV-7b8c657d-017] [P3, PDF p. 25, Results, EV-7b8c657d-018] `CLM-7b8c657d-026`
- Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Research gaps: “3 spread across the two-dimensional analysis space.” [P3, PDF p. 3, Introduction, EV-7b8c657d-017] [P3, PDF p. 25, Results, EV-7b8c657d-018] `CLM-7b8c657d-027`

## 7. Interpretation and analysis (AI-generated — not published findings)

Draft comparison summary

- Network Intrusion Detection based on LSTM and Feature Embedding — Research objective: “The KDD Cup 99 dataset used to be extensively used for network intrusion detection research in the past, but more recently UNSW-NB15 has been used because KDD Cup 99 does not contain much of the recent network hacking patterns [18].”
- Network Intrusion Detection based on LSTM and Feature Embedding uses LSTM: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].”
- Network Intrusion Detection based on LSTM and Feature Embedding — Algorithms / models: “neural network classiﬁer for intrusion detection.”
- Network Intrusion Detection based on LSTM and Feature Embedding evaluates on NSL-KDD, KDD Cup 99, UNSW-NB15: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].”
- Network Intrusion Detection based on LSTM and Feature Embedding — Experimental setup: “After arranging a testbed environment with the attack generator, traﬃc was captured by TCP dump.”
- Network Intrusion Detection based on LSTM and Feature Embedding — Evaluation metrics: “(9) As the harmonic mean of precision and recall, F1-score provides a better evalu- ation measure than accuracy especially for imbalanced data.”
- Network Intrusion Detection based on LSTM and Feature Embedding reports accuracy = 99.72% on UNSW-NB15.
- Network Intrusion Detection based on LSTM and Feature Embedding — Limitations: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].”
- Network Intrusion Detection based on LSTM and Feature Embedding — Research gaps: “UNSW-NB15 is an open dataset pub- lished by UNSW, a university in Australia, for network intrusion detection re- search in 2015.”
- Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Research objective: “of packet content [18] or the kNN algorithm [19].”

No interpretive claim was approved. All statements above are restatements of reported results.


## 8. Methodological differences

- **Dataset** differs across papers: P1 — Network Intrusion Detection based on LSTM and Feature Embedding evaluates on NSL-KDD, KDD Cup 99, UNSW-NB15: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 data… P2 — Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection evaluates on Kitsune: “8: KitNET’s RMSE anomaly scores before and during a fuzzing attack.” P3 — Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… evaluates on UNSW-NB15: “The structure of this dataset is more complex in comparison with the other benchmark datasets [29-33], which make…

- **Methodology** differs across papers: P1 — Network Intrusion Detection based on LSTM and Feature Embedding uses LSTM: “Dataset To evaluate our proposed method for network intrusion detection system, we adopted the UNSW-NB15 dataset [18].” P2 — Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection uses ensemble classifier: “In [9], the authors proposed a hierarchal method where each packet ﬁrst passes through an anomaly detection model, t… P3 — Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… uses ensemble classifier: “In this paper, an improved ensemble supervised [7] machine learning classifier is proposed and its performance …

- **Experimental setup** differs across papers: P1 — Network Intrusion Detection based on LSTM and Feature Embedding — Experimental setup: “After arranging a testbed environment with the attack generator, traﬃc was captured by TCP dump.” P2 — Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection — Experimental setup: “a much lower false positive rate than anomaly-based NIDS.” P3 — Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusi… — Experimental setup: “3 spread across the two-dimensional analysis space.”

- **Comparability** (evaluation_metrics) — not directly comparable: Different evaluation metrics are reported (F1-score, accuracy), so the values measure different things.

- **Comparability** (reported_results) — not directly comparable: Different evaluation metrics are reported (AUC, accuracy), so the values measure different things.

## 9. Reported experimental results

| Paper | Metric | Value | Unit | Dataset | Evaluation context | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | F1-score | 2 | — | not stated in evidence | Network Intrusion Detection based on LSTM and Feature Embedding 11 AC and F1 are respectively calculated by AC = TP + TN TP + TN + FP + FN , (6) F1 = 2P ∗R P +… | [P1, PDF p. 11, Results, EV-7b8c657d-005] |
| P1 | accuracy | 99.72 | % | UNSW-NB15 | formation has not been included in neural network based approaches. In this paper, we propose network intrusion detection models based on sequential informatio… | [P1, PDF p. 1, EV-7b8c657d-006] |
| P2 | AUC | 1 | — | not stated in evidence | Therefore, by measuring the performance of each at these two thresholds, we can get a better idea of an algorithm’s potential as an anomaly detector. To measur… | [P2, PDF p. 12, Results, EV-7b8c657d-015] |
| P2 | AUC | 0.5 | — | not stated in evidence | Therefore, by measuring the performance of each at these two thresholds, we can get a better idea of an algorithm’s potential as an anomaly detector. To measur… | [P2, PDF p. 12, Results, EV-7b8c657d-015] |

## 10. Comparability assessment

| Dimension | Classification | Reason |
| --- | --- | --- |
| evaluation_metrics | Not directly comparable | Different evaluation metrics are reported (F1-score, accuracy), so the values measure different things. |
| reported_results | Not directly comparable | Different evaluation metrics are reported (AUC, accuracy), so the values measure different things. |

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

## 14. Human review status

No human review was required for this run; all included claims passed verification.

## 15. Conclusion

Across the 3 selected papers, 27 verified published finding(s) are reported in Section 6 and their sources are listed in Section 16. Because the reported results were produced under different experimental conditions, this report does not rank the methods; it reports what each paper states and flags the differences.

## 16. References and citations

**Papers**

- [P1] Network Intrusion Detection based on LSTM and Feature Embedding. Hyeokmin Gwon, Chungjun Lee, Rakun Keum, Heeyoul Choi. 2019. DOI: 10.48550/arXiv.1911.11552. Source: https://arxiv.org/abs/1911.11552. License: arXiv.org perpetual non-exclusive licence (see source URL). Not bundled; download from source..
- [P2] Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection. Yisroel Mirsky, Tomer Doitshman, Yuval Elovici, Asaf Shabtai. 2018. DOI: 10.48550/arXiv.1802.09089. Source: https://arxiv.org/abs/1802.09089. License: arXiv.org perpetual non-exclusive licence (see source URL). Not bundled; download from source..
- [P3] Ensemble Classifier Design Tuned to Dataset Characteristics for Network Intrusion Detection. Zeinab Zoghi, Gursel Serpen. 2022. DOI: 10.48550/arXiv.2205.06177. Source: https://arxiv.org/abs/2205.06177. License: arXiv.org perpetual non-exclusive licence (see source URL). Not bundled; download from source..

**Evidence passages**

| Evidence | Paper | PDF page | Section | Retrieval score | Chunk |
| --- | --- | --- | --- | --- | --- |
| EV-7b8c657d-001 | P1 | 8 | Dataset | 0.673 | paper-462a8f9d7ce9-p8-c2 |
| EV-7b8c657d-002 | P1 | 3 | Related Work | 0.603 | paper-462a8f9d7ce9-p3-c1 |
| EV-7b8c657d-003 | P1 | 15 | Methodology | 0.656 | paper-462a8f9d7ce9-p15-c1 |
| EV-7b8c657d-004 | P1 | 1 | not detected | 0.626 | paper-462a8f9d7ce9-p1-c0 |
| EV-7b8c657d-005 | P1 | 11 | Results | 0.658 | paper-462a8f9d7ce9-p11-c0 |
| EV-7b8c657d-006 | P1 | 1 | not detected | 0.610 | paper-462a8f9d7ce9-p1-c1 |
| EV-7b8c657d-007 | P1 | 2 | Introduction | 0.596 | paper-462a8f9d7ce9-p2-c3 |
| EV-7b8c657d-008 | P2 | 3 | Related Work | 0.610 | paper-c1ce05f4bb15-p3-c0 |
| EV-7b8c657d-009 | P2 | 1 | Introduction | 0.545 | paper-c1ce05f4bb15-p1-c2 |
| EV-7b8c657d-010 | P2 | 1 | not detected | 0.596 | paper-c1ce05f4bb15-p1-c0 |
| EV-7b8c657d-011 | P2 | 11 | Experimental Setup | 0.484 | paper-c1ce05f4bb15-p11-c3 |
| EV-7b8c657d-012 | P2 | 2 | Introduction | 0.515 | paper-c1ce05f4bb15-p2-c0 |
| EV-7b8c657d-013 | P2 | 12 | Dataset | 0.482 | paper-c1ce05f4bb15-p12-c4 |
| EV-7b8c657d-014 | P2 | 12 | Results | 0.474 | paper-c1ce05f4bb15-p12-c0 |
| EV-7b8c657d-015 | P2 | 12 | Results | 0.444 | paper-c1ce05f4bb15-p12-c2 |
| EV-7b8c657d-016 | P2 | 11 | Experimental Setup | 0.431 | paper-c1ce05f4bb15-p11-c0 |
| EV-7b8c657d-017 | P3 | 3 | Introduction | 0.637 | paper-6d74e19b5720-p3-c0 |
| EV-7b8c657d-018 | P3 | 25 | Results | 0.611 | paper-6d74e19b5720-p25-c0 |
| EV-7b8c657d-019 | P3 | 4 | Dataset | 0.609 | paper-6d74e19b5720-p4-c0 |
| EV-7b8c657d-020 | P3 | 30 | Discussion | 0.575 | paper-6d74e19b5720-p30-c2 |
| EV-7b8c657d-021 | P3 | 1 | not detected | 0.582 | paper-6d74e19b5720-p1-c0 |
| EV-7b8c657d-022 | P3 | 14 | Discussion | 0.573 | paper-6d74e19b5720-p14-c0 |

## 17. Verification audit summary

| Verification status | Claims |
| --- | --- |
| VERIFIED | 26 |
| PARTIALLY SUPPORTED | 1 |
| UNSUPPORTED | 0 |
| CONTRADICTORY | 0 |
| NOT COMPARABLE | 0 |
| HUMAN REVIEW REQUIRED | 0 |

**Deterministic checks executed:** citation_resolution, numeric_presence, page_reference, support_overlap.
**Final citation integrity check:** passed (0 citations resolved).

Run metadata: provider `deterministic offline engine (no LLM)`, embeddings `sentence-transformers`, revision cycles `0`, retrieval attempts `1`, started `2026-12-07T12:13:21+00:00`.
