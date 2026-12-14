# Synthetic Study C — Random Forest Baseline on CIC-IDS2017

Title: Synthetic Study C — Random Forest Baseline on CIC-IDS2017
Authors: E. Fixture
Year: 2024

> **CONTROLLED SYNTHETIC FIXTURE.** This document was written for ScholarLens AI verification testing.
> It is **not** a published research paper and must never be cited as one.
> It deliberately reports an accuracy that conflicts with Synthetic Study A on the same dataset and metric,
> in order to demonstrate contradiction handling.

---

## 1. Abstract

We report a random forest baseline for binary intrusion detection on CIC-IDS2017. The baseline reaches an
accuracy of 91.2 percent and a recall of 88.4 percent.

---

## 2. Methodology

The classifier is a random forest with 300 trees and a maximum depth of 24, trained on the same 78 flow
features used by convolutional approaches. Class imbalance is handled with balanced class weights.

---

## 3. Dataset

The experiments use the CIC-IDS2017 dataset with 2,401,553 flows after cleaning, split 80/20 into training
and test data.

---

## 4. Experimental Setup

Training runs on 16 CPU cores and completes in 12 minutes. No GPU is used.

---

## 5. Results

On the CIC-IDS2017 test split the random forest reports an accuracy of 91.2 percent, a precision of 92.7
percent and a recall of 88.4 percent for binary attack detection.

---

## 6. Discussion

Tree ensembles remain competitive baselines, but the reported accuracy differs substantially from the
convolutional result reported by other work on the same dataset, which suggests that feature construction
and cleaning decisions matter.

---

## 7. Limitations

Only one dataset is used. The reported accuracy depends on the cleaning procedure applied to the raw CSV
files, which is not standardised across studies.

---

## 8. Conclusion

The random forest baseline reports 91.2 percent accuracy on CIC-IDS2017 under the protocol described here.
