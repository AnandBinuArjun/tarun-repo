# RQ3 — Limitations & Human Verification Effort

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`
> **Research Question**: *What are the key limitations of AI-assisted penetration testing, and to what extent is human verification required to ensure trustworthy results?*

## 1. Pre-Verification vs Post-Verification Reliability

| Model | Reviewed Candidates | Confirmed (TP) | Rejected (FP) | Acceptance Rate | Rejection Rate | Pre-Review Precision | Post-Review Precision | Precision Gain |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| VulnForest | 19 | 16 | 3 | 84.21% | 15.79% | 0.8421 | 1.0 | +0.1579 |
| VulnNeural | 21 | 17 | 4 | 80.95% | 19.05% | 0.8095 | 1.0 | +0.1905 |
| VulnReason | 17 | 16 | 1 | 94.12% | 5.88% | 0.9412 | 1.0 | +0.0588 |

## 2. Human Verification Effort, Abstentions & Stability (5 Seeds)

| Model | Total Verification Time (s) | Mean Time / Candidate (s) | Mean Time / Confirmed (s) | Confirmed / Min | Mean Abstention Rate | F1 Std Dev (5 seeds) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| VulnForest | 936.96 | 49.31 | 58.56 | 1.02 | 0.0312 | 0.042 |
| VulnNeural | 1148.16 | 54.67 | 67.54 | 0.89 | 0.0312 | 0.0355 |
| VulnReason | 811.0 | 47.71 | 50.69 | 1.18 | 0.0562 | 0.0061 |

- **Combined Simulated Human Verification Effort**: `2896.12s` (`48.27 min`) across `57` candidate findings.

## 3. Observed Limitations & Engineering Controls
1. **False Positives & Reviewer Filtering**: `VulnNeural` (`3.2` mean FP) and `VulnForest` (`2.4` mean FP) generate noisy alerts on non-vulnerable controls without human adjudication, whereas `VulnReason` (`1.2` mean FP) lowers false-positive overhead (`811.0s` vs `1148.16s` for `VulnNeural`).
2. **Abstentions & Coverage Gaps**: Models abstain when evidence lacks multi-class signal (`abstention_rate` `0.0312`–`0.0562`) and miss complex logic vulnerabilities requiring interactive state chaining.
3. **Computational & Service Constraints**: `VulnReason` requires `4601.92 MB` peak memory and `25.60s` inference in demo, and is `blocked_ollama_unavailable` on hosts without Ollama (`127.0.0.1:11434`).
4. **Evidence Analysis vs Full Pentesting**: AI classifiers analyse frozen, sanitised HTTP/log observations and **do not** perform autonomous exploitation or interactive multi-step testing.
5. **Why Human Verification Is Mandatory**: Blinded human review elevates precision on reported findings to `1.0` by rejecting false positives, verifying exploitability context, and preventing hallucinated/unsupported claims from entering final reports.
