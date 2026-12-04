# Detection Performance Report

> **Data Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Comparative Metrics

| Metric | Human | VulnForest | VulnNeural | VulnReason |
| :--- | ---: | ---: | ---: | ---: |
| TP | 14 | 15.2 | 15.8 | 16.2 |
| FP | 1 | 2.4 | 3.2 | 1.2 |
| FN | 6 | 4.8 | 4.2 | 3.8 |
| Precision | 0.9333 | 0.864 | 0.8329 | 0.9344 |
| Recall | 0.7 | 0.76 | 0.79 | 0.81 |
| F1 Score | 0.8 | 0.8074 | 0.8094 | 0.8661 |
| Accuracy | 0.7812 | 0.775 | 0.7687 | 0.8438 |

## 2. Statistical Validity Note

Five trial seeds (`[42, 101, 202, 303, 404]`) measure repeated-run consistency only and do not constitute five independent target applications.
