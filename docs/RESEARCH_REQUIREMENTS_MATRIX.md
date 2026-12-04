# Research Requirements Matrix

| ID | Research Question / Requirement | Implementation | Test Case | Status |
| :--- | :--- | :--- | :--- | :--- |
| **RQ1-A** | Matched-input comparison (Manual vs VulnForest, VulnNeural, VulnReason) | `src/aipt/benchmark.py`, `src/aipt/evaluate.py` | `tests/research/test_evaluation.py` | `IMPLEMENTED` (real trials `HUMAN_ACTION_REQUIRED`) |
| **RQ1-B** | High-resolution phase timing & OS RSS resource monitoring | `src/aipt/timing.py`, `src/aipt/resource_monitor.py` | `tests/research/test_timing.py` | `VERIFIED` |
| **RQ2-A** | Verified additional findings beyond manual baseline (`confirmed AI - confirmed manual`) | `compute_rq2_additional_findings` (`src/aipt/evaluate.py`) | `tests/unit/test_evaluation_invariants.py` | `VERIFIED` (real trials `HUMAN_ACTION_REQUIRED`) |
| **RQ3-A** | Granular LLM error taxonomy, hallucination & abstention rates | `src/aipt/inference.py`, `src/aipt/rag.py` | `tests/unit/test_rag.py` | `VERIFIED` (live Ollama `BLOCKED`) |
| **SEC-1** | BlogHub-only scope, loopback URL parsing, fail-closed RBAC | `src/aipt/safety.py`, `backend/auth.py` | `tests/unit/test_bloghub_migration.py`, `tests/security/` | `VERIFIED` |
| **LEAK-1** | Disjoint scenario splits, zero held-out fallback, no scanner verdicts in features | `src/aipt/split.py`, `src/aipt/benchmark.py`, `src/aipt/adapters.py` | `tests/unit/test_ingest_split.py`, `tests/research/test_leakage_regression.py` | `VERIFIED` |
