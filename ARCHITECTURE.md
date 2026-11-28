# Architecture
Offline lab evidence -> import validator -> immutable evidence store -> shared feature pipeline -> independent model adapters -> raw predictions -> canonical findings -> blinded review -> evaluator -> export/UI.
Python 3.11, sklearn, PyTorch, Ollama, FAISS, FastAPI, PostgreSQL, React/TypeScript. CLI is primary; API/UI wrap the same services. Ground truth resides in a separate restricted store. Models receive only observation IDs and sanitised evidence. No model has network or execution tools.
## Interfaces
`fit(train, validation, config) -> artifact`; `predict(observations, artifact) -> findings`; `evaluate(findings, truth, protocol) -> metrics`. Version all schemas. Use UUIDs, UTC timestamps and SHA-256 hashes. Fail closed on incompatible artifacts.
