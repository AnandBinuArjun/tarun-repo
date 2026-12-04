# End-to-End Workflow Time Comparison

> **Data Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Phase Breakdown

| Assessment phase | Human | VulnForest | VulnNeural | VulnReason |
| :--- | ---: | ---: | ---: | ---: |
| Shared evidence acquisition (s) | 380.0 | 12.5 | 12.5 | 12.5 |
| Model training (s) | 0.0 | 0.3531 | 3.391 | 0.0 |
| Inference / analysis (s) | 1590.0 | 0.1276 | 0.299 | 25.5986 |
| Human verification / reporting (s) | 170.0 | 936.96 | 1148.16 | 811.0 |
| Total workflow duration (s) | 2140.0 | 949.94 | 1164.35 | 849.1 |
| Time saving vs Human (%) | 0.0% | 55.61% | 45.59% | 60.32% |

## 2. Resource Summary

- VulnForest: CPU `55.9%`, Memory `160.092 MB`.
- VulnNeural: CPU `80.048%`, Memory `359.206 MB`.
- VulnReason: CPU `89.012%`, Memory `4601.924 MB`.
