# AIPT-RF Final Research Report (BlogHub Controlled Study)

> **Data Provenance Watermark**: `SYNTHETIC_SMOKE_ONLY` — Synthetic smoke fixtures were used because real BlogHub container trials and human baselines have not been collected yet.

## 1. Executive Summary & Comparison Table
| Metric | Manual assessment | VulnForest | VulnNeural | VulnReason |
| :--- | :--- | :--- | :--- | :--- |
| Run status | pending (no human manual assessment submitted) | completed (1/1 runs) | completed (1/1 runs) | blocked_ollama_unavailable |
| Training duration (s) | N/A | 91.7678 | 19.8597 | 0.0 |
| Inference duration (s) | pending | 1.3078 | 0.0879 | 1.352767 |
| Human verification duration (s) | pending | pending | pending | pending |
| Total candidates | pending | 2.0 | 6.0 | blocked |
| Confirmed TP | pending | 0.0 | 0.0 | blocked |
| False positives (FP) | pending | 0.0 | 0.0 | blocked |
| False negatives (FN) | pending | 6.0 | 6.0 | blocked |
| Pending findings | pending | 2.0 | 6.0 | blocked |
| Precision | pending | None | None | blocked |
| Recall | pending | 0.0 | 0.0 | blocked |
| F1 score | pending | 0.0 | 0.0 | blocked |
| Vulnerability coverage | pending | 0.0 | 0.0 | blocked |
| Additional verified vulnerabilities | N/A | pending (manual baseline required) | pending (manual baseline required) | blocked |
| Peak memory usage (MB) | N/A | 3.6412 | 0.1774 | blocked |
| Average CPU usage (%) | N/A | 84.81 | 53.24 | blocked |
| Average GPU usage (MB) | N/A | CPU-only | CPU-only | blocked |

## 2. Environment & Hardware
- OS: `Windows-11-10.0.26300-SP0`, Python `3.12.10`, CPU cores: `8`, CUDA: `False`

## 3. Research Questions Status
- **RQ1**: Evidence-analysis smoke timings and metrics recorded for VulnForest and VulnNeural; Manual baseline and live VulnReason pending.
- **RQ2**: Pending locked manual baseline and independent human adjudication.
- **RQ3**: VulnReason outage (`Ollama unreachable`) honestly captured as `blocked_ollama_unavailable`; human verification pending.

## 4. Conclusion
All software pipelines, timing instrumentation, resource monitors, and reporting modules are verified. Final academic conclusions remain pending real BlogHub container trials, live Ollama runs, manual baseline, and blinded human verification.
