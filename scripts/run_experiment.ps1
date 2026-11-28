param(
    [string]$ObsFile = "data/fixtures/synthetic_observations.json",
    [string]$LabelsFile = "data/fixtures/synthetic_labels.json",
    [string]$GroundTruthFile = "data/fixtures/synthetic_ground_truth.json",
    [string]$CorpusFile = "data/fixtures/synthetic_knowledge/cwe_reference.json"
)

$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src;."

python -m aipt.cli import --observations $ObsFile --labels $LabelsFile --out data/processed
python -m aipt.cli split --observations data/processed/observations.json --seed 42 --out data/splits/split_manifest.json
python -m aipt.cli train --model forest --observations data/processed/observations.json --labels data/processed/labels.json --split data/splits/split_manifest.json --seed 42 --out artifacts/run_forest
python -m aipt.cli train --model neural --observations data/processed/observations.json --labels data/processed/labels.json --split data/splits/split_manifest.json --seed 42 --out artifacts/run_neural
python -m aipt.cli build-index --corpus $CorpusFile --out artifacts/rag_index
python -m aipt.cli predict --model forest --observations data/processed/observations.json --artifact-dir artifacts/run_forest --out artifacts/predictions
python -m aipt.cli predict --model neural --observations data/processed/observations.json --artifact-dir artifacts/run_neural --out artifacts/predictions
python -m aipt.cli predict --model rules --observations data/processed/observations.json --out artifacts/predictions
python scripts/export_results.py --predictions-dir artifacts/predictions --ground-truth $GroundTruthFile --out artifacts/export
