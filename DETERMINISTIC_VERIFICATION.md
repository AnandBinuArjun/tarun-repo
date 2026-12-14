# Deterministic Verification Engine

Implemented in `src/aipt/verification/engine.py` and `src/aipt/verification/rules.py` (`RULE_VERSION = "1.0.0"`).

## Outcomes
- `SUPPORTED`: finding passed scope, snapshot, evidence ID, canonical deduplication, and CWE indicator matching rules.
- `INCONCLUSIVE`: model abstained or no deterministic indicator matched; retained for human adjudication.
- `REJECTED`: out-of-scope target, snapshot mismatch, missing/unknown `evidence_ids`, or duplicate canonical key. Preserved for false-rejection evaluation.

## Covered Vulnerability Categories
`CWE-89` (SQLi), `CWE-79` (XSS), `CWE-1336` (SSTI), `CWE-639` (IDOR), `CWE-284` (Broken Access Control), `CWE-22` (Path Traversal), `CWE-287` (Auth Weaknesses), `CWE-798` (Hardcoded Credentials), `CWE-693` (Security Headers/Misconfiguration), `CWE-200` (Sensitive Data Exposure), `CWE-352` (CSRF), and `CWE-918` (SSRF).
