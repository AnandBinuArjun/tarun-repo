# AIPT-RF Results & Report Index

## Empirical Research Status (`REAL_BLOGHUB_EXPERIMENT`)

> **Status**: Real BlogHub experiment not yet completed. No empirically validated final research results are available.

| Category | Directory | Provenance | Status |
| :--- | :--- | :--- | :--- |
| **Latest Real Experiment** | `results/real_bloghub/` | `REAL_BLOGHUB_EXPERIMENT` | `BLOCKED_DOCKER_OLLAMA_HUMAN_PENDING` |
| **Final Comparative Experiment** | `results/final_comparison/` | `REAL_BLOGHUB_EXPERIMENT` | `PENDING_REAL_TRIALS_AND_HUMAN_BASELINE` |
| **Synthetic Demonstration** | `results/demo_study/` | `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE` | `AVAILABLE` |
| **Historical Smoke Tests** | `results/synthetic_smoke/` (and `results/experiments/`) | `SYNTHETIC_SMOKE_ONLY` | `AVAILABLE` |

## Pending Prerequisites for Real Research
- Docker Desktop / Compose running isolated BlogHub (`127.0.0.1:5001`) with `runtime_containment_verified == true`.
- Local Ollama (`127.0.0.1:11434`) with `qwen2.5:7b-instruct`.
- Locked human manual baseline (`/manual/sessions`) and blinded human verification (`/findings/{id}/reviews`).
