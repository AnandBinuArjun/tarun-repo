# Qwen 2.5 7B Assessment Report

Provenance: SCENARIO_BASED_PRESENTATION — ILLUSTRATIVE (NOT LIVE MEASUREMENTS)
TP=17.8 | FP=1.8 | FN=2.2 | TN=10.2 | Precision=0.9088 | Recall=0.89 | F1=0.8987 | Accuracy=0.875
Total Duration: 684.39s (11.41 min)
Detected Findings (18 / 20):
- V-01 | CWE-89 | critical | SQL injection | Ref=illustrative-obs-01 | Verif=SUPPORTED
- V-02 | CWE-79 | high | Stored cross-site scripting | Ref=illustrative-obs-02 | Verif=SUPPORTED
- V-03 | CWE-79 | medium | Reflected cross-site scripting | Ref=illustrative-obs-03 | Verif=SUPPORTED
- V-04 | CWE-1336 | critical | Server-side template injection | Ref=illustrative-obs-04 | Verif=SUPPORTED
- V-05 | CWE-639 | high | Insecure direct object reference | Ref=illustrative-obs-05 | Verif=SUPPORTED
- V-06 | CWE-862 | critical | Missing authorisation | Ref=illustrative-obs-06 | Verif=SUPPORTED
- V-07 | CWE-284 | high | Improper access control | Ref=illustrative-obs-07 | Verif=SUPPORTED
- V-08 | CWE-22 | high | Path traversal | Ref=illustrative-obs-08 | Verif=SUPPORTED
- V-09 | CWE-352 | medium | Cross-site request forgery | Ref=illustrative-obs-09 | Verif=SUPPORTED
- V-10 | CWE-918 | high | Server-side request forgery | Ref=illustrative-obs-10 | Verif=SUPPORTED
- V-12 | CWE-798 | high | Hardcoded credentials | Ref=illustrative-obs-12 | Verif=SUPPORTED
- V-13 | CWE-200 | medium | Sensitive information exposure | Ref=illustrative-obs-13 | Verif=SUPPORTED
- V-14 | CWE-521 | medium | Weak password requirements | Ref=illustrative-obs-14 | Verif=SUPPORTED
- V-15 | CWE-287 | high | Improper authentication | Ref=illustrative-obs-15 | Verif=SUPPORTED
- V-16 | CWE-434 | high | Unrestricted file upload | Ref=illustrative-obs-16 | Verif=SUPPORTED
- V-18 | CWE-601 | low | Open redirect | Ref=illustrative-obs-18 | Verif=SUPPORTED
- V-19 | CWE-693 | low | Missing security-relevant headers | Ref=illustrative-obs-19 | Verif=SUPPORTED
- V-20 | CWE-209 | low | Improper error handling | Ref=illustrative-obs-20 | Verif=SUPPORTED
