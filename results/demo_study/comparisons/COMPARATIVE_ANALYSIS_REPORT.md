# Vulnerability Comparison Matrix (Demo Study)

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

| ID | Title | CWE | Component | Severity | Human | VulnForest | VulnNeural | VulnReason |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| V-01 | SQL Injection in Login | CWE-89 | auth | critical | YES | NO | NO | NO |
| V-02 | SQL Injection in Search | CWE-89 | search | high | YES | YES | YES | YES |
| V-03 | Stored XSS in Post Body | CWE-79 | posts | high | YES | YES | YES | YES |
| V-04 | Reflected XSS in Comment Preview | CWE-79 | comments | medium | YES | YES | YES | YES |
| V-05 | Server-Side Template Injection | CWE-1336 | templates | critical | NO | YES | YES | YES |
| V-06 | IDOR on Draft Post Edit | CWE-639 | posts | high | YES | YES | YES | NO |
| V-07 | Broken Access Control on Admin Export | CWE-284 | admin | critical | YES | YES | YES | YES |
| V-08 | Weak Password Hashing Policy | CWE-328 | auth | medium | YES | YES | YES | YES |
| V-09 | Predictable Session Token | CWE-330 | session | high | NO | NO | YES | YES |
| V-10 | Path Traversal in Attachment Download | CWE-22 | uploads | high | YES | YES | YES | YES |
| V-11 | XXE in XML Feed Importer | CWE-611 | importer | high | NO | NO | NO | NO |
| V-12 | SSRF in Link Preview Fetcher | CWE-918 | preview | high | NO | YES | YES | YES |
| V-13 | Open Redirect on Logout | CWE-601 | auth | low | YES | YES | YES | YES |
| V-14 | Exposed .git Metadata Directory | CWE-538 | static | medium | YES | YES | YES | YES |
| V-15 | Flask Debug Traceback Exposure | CWE-215 | core | medium | YES | YES | YES | YES |
| V-16 | Missing Security Headers (CSP/HSTS) | CWE-693 | headers | low | YES | YES | YES | YES |
| V-17 | CSRF on Profile Email Change | CWE-352 | profile | medium | YES | YES | YES | YES |
| V-18 | Unrestricted File Upload MIME | CWE-434 | uploads | high | YES | YES | YES | YES |
| V-19 | Verbose SQL Error Disclosure | CWE-209 | api | low | NO | YES | YES | NO |
| V-20 | Race Condition in Coupon/Vote Counter | CWE-362 | voting | medium | NO | NO | NO | YES |
