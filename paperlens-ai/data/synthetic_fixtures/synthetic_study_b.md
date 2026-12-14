# Synthetic Study B — LSTM Sequence Model for Intrusion Detection

Title: Synthetic Study B — LSTM Sequence Model for Intrusion Detection
Authors: C. Fixture, D. Fixture
Year: 2024

> **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing.
> It is **not** a published research paper and must never be cited as one.

---

## 1. Abstract

We investigate a long short-term memory (LSTM) network with categorical feature embeddings for intrusion
detection on UNSW-NB15. The model reports an accuracy of 99.0 percent in binary classification.

---

## 2. Introduction

Sequence models can exploit the ordering of connection records. We test whether an LSTM improves binary
attack detection relative to fully connected baselines.

---

## 3. Methodology

The classifier is a two-layer LSTM with 128 hidden units followed by a dense output layer. Categorical
features are embedded into 8-dimensional vectors. Training uses early stopping on a validation split.

---

## 4. Dataset

Experiments use the UNSW-NB15 dataset, which contains 257,673 connection records in its full version.
We evaluate binary classification (normal versus attack) only.

---

## 5. Experimental Setup

The dataset is split into 70 percent training and 30 percent testing with stratified sampling. All models
are trained for 40 epochs on a single GPU.

---

## 6. Results

The LSTM reports an accuracy of 99.0 percent, a precision of 98.6 percent and a recall of 98.2 percent on the
UNSW-NB15 test split. Multi-class results are not reported in this fixture.

---

## 7. Discussion

The sequence model captures short-range dependencies between consecutive records and reduces false negatives
relative to the fully connected baseline described in our internal comparison.

---

## 8. Limitations

Only binary classification is evaluated. The dataset contains synthetic traffic generated in a controlled
testbed, which limits conclusions about operational deployment. No cross-dataset experiment is performed.

---

## 9. Conclusion

The reported accuracy of 99.0 percent applies to binary detection on UNSW-NB15 under the described protocol.
