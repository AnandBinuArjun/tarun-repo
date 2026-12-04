# AIPT-RF Final Research Report (BlogHub Controlled Study)

> **Data Provenance Watermark**: `SYNTHETIC_SMOKE_ONLY`.

## 1. Executive Summary & Comparison Table
| Metric | Manual assessment | VulnForest | VulnNeural | VulnReason |
| :--- | :--- | :--- | :--- | :--- |
| Run status | pending (no human manual assessment submitted) | completed (1/1 runs) | completed (1/1 runs) | blocked_ollama_unavailable |
| Training duration (s) | N/A | 71.0945 | 15.6256 | blocked_ollama_unavailable |
| Inference duration (s) | pending | 0.9127 | 0.0672 | blocked_ollama_unavailable |
| Human verification duration (s) | pending | pending | pending | pending |
| Total candidates | pending | 2.0 | 6.0 | blocked_ollama_unavailable |
| Confirmed TP | pending | 0.0 | 0.0 | blocked_ollama_unavailable |
| False positives (FP) | pending | 0.0 | 0.0 | blocked_ollama_unavailable |
| False negatives (FN) | pending | 6.0 | 6.0 | blocked_ollama_unavailable |
| Pending findings | pending | 2.0 | 6.0 | blocked_ollama_unavailable |
| Precision | pending | None | None | blocked_ollama_unavailable |
| Recall | pending | 0.0 | 0.0 | blocked_ollama_unavailable |
| F1 score | pending | 0.0 | 0.0 | blocked_ollama_unavailable |
| Vulnerability coverage | pending | 0.0 | 0.0 | blocked_ollama_unavailable |
| Additional verified vulnerabilities | N/A | pending (manual baseline required) | pending (manual baseline required) | blocked_ollama_unavailable |
| Peak memory usage (MB) | N/A | 3.6413 | 0.1784 | blocked_ollama_unavailable |
| Average CPU usage (%) | N/A | 95.86 | 92.78 | blocked_ollama_unavailable |
| Average GPU usage (MB) | N/A | CPU-only | CPU-only | blocked_ollama_unavailable |

## 2. Environment & Hardware
- OS: `Windows-11-10.0.26300-SP0`, Python `3.12.10`, CPU cores: `8`, CUDA: `False`

## 3. Research Questions Status
- **RQ1**: Evidence-analysis smoke timings and metrics recorded for VulnForest and VulnNeural; Manual baseline and live VulnReason pending.
- **RQ2**: Pending locked manual baseline and independent human adjudication.
- **RQ3**: VulnReason outage (`Ollama unreachable`) honestly captured as `blocked_ollama_unavailable`; human verification pending.

## 4. Conclusion
All software pipelines, timing instrumentation, resource monitors, and reporting modules are verified. Final academic conclusions remain pending real BlogHub container trials, live Ollama runs, manual baseline, and blinded human verification.
