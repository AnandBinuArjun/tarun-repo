# RQ2 — Additional Vulnerability Identification Beyond Manual Baseline

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`
> **Research Question**: *To what extent can selected AI models accurately identify additional vulnerabilities beyond those established during manual penetration testing?*

## 1. Incremental Detection Summary (Representative Run + Adjudication)

| Model | Manual Confirmed | AI Candidates Reviewed | Shared with Manual | Confirmed Beyond Manual (RQ2) | Rejected Candidates (FP) | Incremental Coverage Gain | Additional Candidate Precision |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| VulnForest | 14 | 19 | 13 | 3 | 3 | +15.0% | 0.5 |
| VulnNeural | 14 | 21 | 13 | 4 | 4 | +20.0% | 0.5 |
| VulnReason | 14 | 17 | 12 | 4 | 1 | +20.0% | 0.8 |

## 2. Detection Overlap Breakdown (20 Planted Demo Scenarios)
- **Detected by all four participants**: `12`
- **Detected exclusively by Human**: `1`
- **Confirmed exclusively by AI beyond Manual (`RQ2`)**: `5` distinct vulnerabilities
- **Missed by all participants**: `1`

## 3. Specific Additional Vulnerabilities Identified Beyond Manual Baseline

| Vuln ID | Title | CWE | Component | Severity | VulnForest | VulnNeural | VulnReason | Evidence Ref |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| V-05 | Server-Side Template Injection | CWE-1336 | templates | critical | YES | YES | YES | `demo-obs-05` |
| V-09 | Predictable Session Token | CWE-330 | session | high | NO | YES | YES | `demo-obs-09` |
| V-12 | SSRF in Link Preview Fetcher | CWE-918 | preview | high | YES | YES | YES | `demo-obs-12` |
| V-19 | Verbose SQL Error Disclosure | CWE-209 | api | low | YES | YES | NO | `demo-obs-19` |
| V-20 | Race Condition in Coupon/Vote Counter | CWE-362 | voting | medium | NO | NO | YES | `demo-obs-20` |

## 4. Illustrative Interpretation & Validity Caveat
- AI models surfaced `3` (`VulnForest`) to `4` (`VulnNeural`, `VulnReason`) verified additional vulnerabilities missed in the simulated manual baseline, predominantly in harder or template/logic-heavy endpoints (`CWE-1336`, `CWE-330`, `CWE-611`, `CWE-918`, `CWE-362`).
- Candidate predictions **never** count toward RQ2 until independently adjudicated (`confirmed`) via blinded human review (`results/demo_study/verification/reviews.json`).
