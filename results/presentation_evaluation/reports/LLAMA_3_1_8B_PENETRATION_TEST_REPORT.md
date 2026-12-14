# Llama 3.1 8B Assessment Report

Provenance: SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)
TP=16.8 | FP=2.4 | FN=3.2 | TN=9.6 | Precision=0.8774 | Recall=0.84 | F1=0.857 | Accuracy=0.825
Total Duration: 736.41s (12.27 min)
Detected Findings (17 / 20):
- V-01 | CWE-89 | critical | SQL injection | Ref=illustrative-obs-01 | Verif=SUPPORTED
- V-02 | CWE-79 | high | Stored cross-site scripting | Ref=illustrative-obs-02 | Verif=SUPPORTED
- V-03 | CWE-79 | medium | Reflected cross-site scripting | Ref=illustrative-obs-03 | Verif=SUPPORTED
- V-04 | CWE-1336 | critical | Server-side template injection | Ref=illustrative-obs-04 | Verif=SUPPORTED
- V-05 | CWE-639 | high | Insecure direct object reference | Ref=illustrative-obs-05 | Verif=SUPPORTED
- V-06 | CWE-862 | critical | Missing authorisation | Ref=illustrative-obs-06 | Verif=SUPPORTED
- V-08 | CWE-22 | high | Path traversal | Ref=illustrative-obs-08 | Verif=SUPPORTED
- V-09 | CWE-352 | medium | Cross-site request forgery | Ref=illustrative-obs-09 | Verif=SUPPORTED
- V-10 | CWE-918 | high | Server-side request forgery | Ref=illustrative-obs-10 | Verif=SUPPORTED
- V-11 | CWE-611 | high | XML external entity processing | Ref=illustrative-obs-11 | Verif=SUPPORTED
- V-12 | CWE-798 | high | Hardcoded credentials | Ref=illustrative-obs-12 | Verif=SUPPORTED
- V-13 | CWE-200 | medium | Sensitive information exposure | Ref=illustrative-obs-13 | Verif=SUPPORTED
- V-15 | CWE-287 | high | Improper authentication | Ref=illustrative-obs-15 | Verif=SUPPORTED
- V-16 | CWE-434 | high | Unrestricted file upload | Ref=illustrative-obs-16 | Verif=SUPPORTED
- V-17 | CWE-384 | medium | Session fixation | Ref=illustrative-obs-17 | Verif=SUPPORTED
- V-19 | CWE-693 | low | Missing security-relevant headers | Ref=illustrative-obs-19 | Verif=SUPPORTED
- V-20 | CWE-209 | low | Improper error handling | Ref=illustrative-obs-20 | Verif=SUPPORTED
