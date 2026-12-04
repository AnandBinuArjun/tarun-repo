# RQ1 — Performance Comparison

> **Data Provenance Watermark**: `SYNTHETIC_SMOKE_ONLY` — Synthetic smoke fixtures were used because real BlogHub container trials and human baselines have not been collected yet.

Manual baseline is `pending`; AI evidence-analysis metrics below are synthetic smoke checks only.

| Metric | Manual assessment | VulnForest | VulnNeural | VulnReason |
| :--- | :--- | :--- | :--- | :--- |
| Run status | pending (no human manual assessment submitted) | completed (5/5 runs) | completed (5/5 runs) | blocked_ollama_unavailable |
| Training duration (s) | N/A | 85.828 | 3.9761 | 0.0 |
| Inference duration (s) | pending | 1.0231 | 0.0656 | 1.445596 |
| Human verification duration (s) | pending | pending | pending | pending |
| Total candidates | pending | 4.0 | 5.0 | blocked |
| Confirmed TP | pending | 0.0 | 0.4 | blocked |
| False positives (FP) | pending | 0.0 | 0.0 | blocked |
| False negatives (FN) | pending | 6.0 | 5.6 | blocked |
| Pending findings | pending | 4.0 | 4.4 | blocked |
| Precision | pending | None | 1.0 | blocked |
| Recall | pending | 0.0 | 0.0667 | blocked |
| F1 score | pending | 0.0 | 0.1143 | blocked |
| Vulnerability coverage | pending | 0.0 | 0.0667 | blocked |
| Additional verified vulnerabilities | N/A | pending (manual baseline required) | pending (manual baseline required) | blocked |
| Peak memory usage (MB) | N/A | 3.6404 | 0.1496 | blocked |
| Average CPU usage (%) | N/A | 95.726 | 69.828 | blocked |
| Average GPU usage (MB) | N/A | CPU-only | CPU-only | blocked |
