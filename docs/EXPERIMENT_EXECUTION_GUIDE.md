# Experiment Execution Guide

## 1. Synthetic Smoke (CI / Pipeline Verification)
```bash
python scripts/run_bloghub_experiment.py --mode synthetic_smoke --seeds 42
```

## 2. Isolated Synthetic Demonstration (`SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`)
```bash
python scripts/generate_demo_study.py --out results/demo_study --seed 42 --scenarios 20
```

## 3. Real BlogHub Experiment (`REAL_BLOGHUB_EXPERIMENT`)
Requires `runtime_containment_verified == true` (Docker running isolated BlogHub on `127.0.0.1:5001`) and genuine non-synthetic observations:
```bash
python scripts/run_bloghub_experiment.py --mode real_bloghub \
  --observations data/processed/bloghub/observations.json \
  --labels data/processed/bloghub/labels.json \
  --ground-truth data/evaluator_private/ground_truth.json \
  --corpus data/knowledge/cwe_reference.json \
  --results-dir results/real_bloghub
```

## 4. Final Comparison (`REAL_BLOGHUB_EXPERIMENT` + Locked Manual + Verified Reviews)
```bash
python scripts/run_bloghub_experiment.py --mode final_comparison \
  --observations data/processed/bloghub/observations.json \
  --labels data/processed/bloghub/labels.json \
  --ground-truth data/evaluator_private/ground_truth.json \
  --corpus data/knowledge/cwe_reference.json \
  --manual-baseline results/real_bloghub/manual_baseline.json \
  --reviews results/real_bloghub/reviews.json \
  --results-dir results/final_comparison
```
