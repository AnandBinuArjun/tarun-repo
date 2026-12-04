# VulnReason Validation Report (Task 08)

- **Status**: `BLOCKED` (`ollama` is not installed or listening on `http://127.0.0.1:11434` on this Windows host).
- **Root Cause**: Connection to `http://127.0.0.1:11434` fails because no Ollama daemon is installed/running; `VulnReason` preserves `blocked_ollama_unavailable` and does not substitute `StubLocalTransport`.
- **Error Taxonomy Implemented**: `VulnReasonMetrics.error_taxonomy` in `src/aipt/inference.py` classifies `timeout`, `service_unavailable`, `connection_failure`, `invalid_json`, `schema_validation_failure`, `unsupported_evidence`, and `successful_inference`.
- **Operator Setup Instructions (Windows 11)**:
  1. Install Ollama for Windows (`https://ollama.com/download/windows`) with operator approval.
  2. Pull `qwen2.5:7b-instruct` (`ollama pull qwen2.5:7b-instruct`) before isolating the laboratory network.
  3. Re-run `python -m aipt.cli benchmark --seeds 42,101,202,303,404 --models vuln_reason`.
