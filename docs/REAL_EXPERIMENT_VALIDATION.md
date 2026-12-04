# Real Experiment Validation

- **Status**: `BLOCKED` (Docker and Ollama are not installed on this Windows host; human manual baseline and blinded reviews are pending).
- `execute_bloghub_workflow(..., mode="real_bloghub")` and `mode="final_comparison"` enforce fail-closed runtime containment (`runtime_containment_verified == true`) and reject synthetic observations.
