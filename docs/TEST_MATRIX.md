# AIPT-RF Test Matrix

| Suite | File | Scope |
| :--- | :--- | :--- |
| Unit — Schemas | `tests/unit/test_schemas.py` | Observation SHA-256, tri-state unknown vs absent, canonical keys, deduplication, RAG schema |
| Unit — Ingest & Split | `tests/unit/test_ingest_split.py` | Bounded imports, secret rejection, duplicate/near-dup detection, disjoint family splits, manual locking |
| Unit — Canonical & Eval Invariants | `tests/unit/test_evaluation_invariants.py` | Canonical Identity v2, `pending_review` != FP, `coverage in [0,1]`, RQ2 novelty split, `diagnose` diffs |
| Unit — VulnForest | `tests/unit/test_forest.py` | Masked training, determinism, unseen categories, single-class abstention, permutation importance, SHA-256 tamper |
| Unit — VulnNeural | `tests/unit/test_neural.py` | Masked BCE loss, checkpoint roundtrip, SHA-256 tamper, reproducibility & resource logging |
| Unit — VulnReason RAG | `tests/unit/test_rag.py` | Corpus isolation, vector index build/retrieve, citation/doc-ID validation, abstention, retrieval-off ablation |
| Unit — Lab Safety & Adapters | `tests/unit/test_lab_adapters_and_safety.py` | `LabScopePolicy`, kill switch, Nmap XML / ZAP JSON offline parsing, Cohen's kappa |
| Integration — API Workflow | `tests/integration/test_api_workflow.py` | Import -> RBAC -> Experiment -> `rule_baseline`/`vuln_forest`/`vuln_neural` runs -> cancel -> review -> CSV/JSON export |
| Security & Reproducibility | `tests/security/test_security_and_reproducibility.py` | Fail-closed auth (503/403), weak token rejection, SQLi, prompt injection wrapping, external URL blocking, cluster bootstrap |
