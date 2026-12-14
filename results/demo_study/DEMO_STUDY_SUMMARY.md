# Demo Study Overview

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`
- **Planted Demo Scenarios**: `20` | **Non-Vulnerable Controls**: `12` | **Seeds**: `[42, 101, 202, 303, 404]`

| Participant | TP | FP | FN | Precision | Recall | F1 | AI+Review (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Human (simulated-assessor-01) | 14 | 1 | 6 | 0.9333 | 0.7 | 0.8 | 2140.0 |
| VulnForest | 15.2 | 2.4 | 4.8 | 0.864 | 0.76 | 0.8074 | 949.94 |
| VulnNeural | 15.8 | 3.2 | 4.2 | 0.8329 | 0.79 | 0.8094 | 1164.35 |
| VulnReason | 16.2 | 1.2 | 3.8 | 0.9344 | 0.81 | 0.8661 | 849.1 |
