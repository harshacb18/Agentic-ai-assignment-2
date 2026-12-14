# Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD

Title: Synthetic Study D — Autoencoder Anomaly Detection on NSL-KDD
Authors: F. Fixture, G. Fixture
Year: 2023

> **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing.
> It is **not** a published research paper and must never be cited as one.

---

## 1. Abstract

We evaluate an unsupervised autoencoder for anomaly-based intrusion detection on NSL-KDD. The model is
trained only on normal traffic and flags deviations at inference time.

---

## 2. Methodology

The detector is a symmetric autoencoder with a 64-dimensional bottleneck, trained to reconstruct normal
traffic. Flows whose reconstruction error exceeds a threshold tuned on a validation set are flagged as
attacks.

---

## 3. Dataset

We use NSL-KDD, which contains 125,973 training records and 22,544 test records. Only normal records from
the training set are used during unsupervised training.

---

## 4. Experimental Setup

Training takes 20 minutes on a single GPU. The reconstruction-error threshold is selected to keep the false
positive rate below 5 percent.

---

## 5. Results

The autoencoder reports an accuracy of 87.5 percent and a detection rate of 92.1 percent with a false
positive rate of 4.3 percent on the NSL-KDD test set. Because training is unsupervised, no attack labels
are used to fit the model.

---

## 6. Discussion

Unsupervised training allows the detector to flag attack types that were never observed during training,
at the cost of a higher false positive rate than supervised classifiers.

---

## 7. Limitations

NSL-KDD is an older benchmark derived from KDD Cup 99 and may not represent modern traffic. The threshold
selection procedure requires labelled validation data despite unsupervised training.

---

## 8. Conclusion

An autoencoder reaches 87.5 percent accuracy and a 92.1 percent detection rate on NSL-KDD under the
described protocol.
