# Real Experiment Execution Guide (PowerShell & Bash)

1. Start isolated BlogHub (`http://127.0.0.1:5001`) via Docker and verify `runtime_containment_verified == true`.
2. Start local Ollama (`http://127.0.0.1:11434`) with `qwen2.5:7b-instruct`.
3. Collect sanitised real BlogHub observations (`is_synthetic: false`).
4. Complete timed human manual baseline (`/manual/sessions`) and blinded reviews (`/findings/{id}/reviews`).
5. Run `scripts/run_bloghub_experiment.py --mode final_comparison` with explicit `--observations`, `--labels`, `--ground-truth`, `--corpus`, `--manual-baseline`, and `--reviews` paths.
