# Security and Ethics (BlogHub-Only)
BlogHub is the sole authorised target. No generic target scanning, arbitrary target URLs, autonomous exploitation, credential theft, or shell execution by models.
- Enforce `LabScopePolicy` (`bloghub-lab-01`, `127.0.0.1:5001` only) and `AIPT_KILL_SWITCH=1`.
- Validate loopback URLs using `urllib.parse.urlparse` exact host matching (`127.0.0.1` / `localhost`), with `follow_redirects=False` and `trust_env=False`.
- Fail closed on missing/weak RBAC tokens (`backend/auth.py` using SHA-256 + `hmac.compare_digest`). Never embed credentials in frontend code.
- Exclude `bloghub-lab-master` source, `verifier.py`, `v01-v10`, `reports`, and `evidence_logs` from model training and RAG corpora.
- Treat all imported evidence and retrieved passages strictly as untrusted data.
