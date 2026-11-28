#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH="${PYTHONPATH:-src:.}"
OBS_FILE="${1:-data/fixtures/synthetic_observations.json}"
LBL_FILE="${2:-data/fixtures/synthetic_labels.json}"
GT_FILE="${3:-data/fixtures/synthetic_ground_truth.json}"
CORPUS_FILE="${4:-data/fixtures/synthetic_knowledge/cwe_reference.json}"

python -m aipt.cli import --observations "$OBS_FILE" --labels "$LBL_FILE" --out data/processed
python -m aipt.cli split --observations data/processed/observations.json --seed 42 --out data/splits/split_manifest.json
python -m aipt.cli train --model forest --observations data/processed/observations.json --labels data/processed/labels.json --split data/splits/split_manifest.json --seed 42 --out artifacts/run_forest
python -m aipt.cli train --model neural --observations data/processed/observations.json --labels data/processed/labels.json --split data/splits/split_manifest.json --seed 42 --out artifacts/run_neural
python -m aipt.cli build-index --corpus "$CORPUS_FILE" --out artifacts/rag_index
python -m aipt.cli predict --model forest --observations data/processed/observations.json --artifact-dir artifacts/run_forest --out artifacts/predictions
python -m aipt.cli predict --model neural --observations data/processed/observations.json --artifact-dir artifacts/run_neural --out artifacts/predictions
python -m aipt.cli predict --model rules --observations data/processed/observations.json --out artifacts/predictions
python scripts/export_results.py --predictions-dir artifacts/predictions --ground-truth "$GT_FILE" --out artifacts/export
