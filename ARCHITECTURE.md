# Architecture (BlogHub-Only)
Offline BlogHub lab evidence -> import validator -> immutable evidence store -> shared feature pipeline -> independent model adapters (VulnForest, VulnNeural, VulnReason) -> raw predictions -> canonical findings -> blinded review -> evaluator -> export/UI.
BlogHub (`127.0.0.1:5001`) is the sole authorised target. AIPT-RF API runs on `127.0.0.1:8000`; UI on `127.0.0.1:5173`; local Ollama on `127.0.0.1:11434`.
Python 3.12, sklearn, PyTorch, Ollama, FAISS/NumPy fallback, FastAPI, PostgreSQL/SQLite, React/TypeScript. Ground truth and historical evaluator scripts (`bloghub-lab-master/reports`, `v01-v10`, `verifier.py`) remain strictly isolated from model inputs.
## Interfaces
`fit(train, validation, config) -> artifact`; `predict(observations, artifact) -> findings`; `evaluate(findings, truth, protocol) -> metrics`. Version all schemas. Use UUIDs, UTC timestamps and SHA-256 hashes. Fail closed on incompatible artifacts or containment failures.
