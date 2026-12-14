# Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection

Title: Synthetic Study A — Convolutional Network for Flow-Based Intrusion Detection
Authors: A. Fixture, B. Fixture
Year: 2024

> **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing.
> It is **not** a published research paper and must never be cited as one. Its numbers exist only to
> exercise the verification, contradiction-detection and correction workflows.

---

## 1. Abstract

We evaluate a one-dimensional convolutional neural network for network intrusion detection on the
CIC-IDS2017 dataset. The model reaches an accuracy of 98.0 percent and an F1-score of 97.1 percent in
binary attack detection. These figures are reported for the controlled synthetic fixture only.

---

## 2. Introduction

Intrusion detection remains a central problem for network operators. Deep learning has been proposed as a
way to learn discriminative flow representations without manual feature engineering.

---

## 3. Methodology

We propose a 1D convolutional neural network (CNN) with three convolutional blocks and a dense
classification head. Each network flow is represented by 78 statistical features extracted with CICFlowMeter.
The model is trained with the Adam optimiser for 30 epochs with a batch size of 256.

---

## 4. Dataset

All experiments use the CIC-IDS2017 dataset, which contains approximately 2,830,000 network flows captured
over five days. We merge the CSV files and remove rows with missing values, leaving 2,401,553 flows.
The data is split into 80 percent training and 20 percent testing.

---

## 5. Experimental Setup

Experiments run on a workstation with one NVIDIA GPU, 32 GB of RAM and Python 3.11. Training takes
approximately 45 minutes per run.

---

## 6. Results

The proposed CNN reports an accuracy of 98.0 percent, a precision of 97.4 percent, a recall of 96.8 percent
and an F1-score of 97.1 percent on the CIC-IDS2017 test split. The false positive rate is 2.1 percent.

---

## 7. Discussion

The CNN performs strongly on known attack families. Performance on rare attack classes is lower, and the
confusion matrix shows that infiltration attempts are frequently misclassified.

---

## 8. Limitations

Results are obtained on a single dataset (CIC-IDS2017) and are not tested for cross-dataset generalisation.
No temporal split is used, so flows from the same day appear in both training and test data.

---

## 9. Conclusion

A 1D CNN detects attacks on CIC-IDS2017 with high reported accuracy under the described protocol.
