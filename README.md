# AIPT-RF: AI-Assisted Penetration Testing Research Framework

An offline, reproducible academic research framework for comparing **manual security evidence assessment** against three AI evidence-analysis models—**VulnForest** (Random Forest), **VulnNeural** (PyTorch MLP), and **VulnReason** (local LLM + RAG)—plus a deterministic rule-based control (**DeterministicRuleBaseline**).

> **Scientific Honesty & Scope Notice**
> - This repository contains **verified, tested research software** (`42 passed` in `pytest -v`, production frontend build `830ms`).
> - Synthetic fixtures in `data/fixtures/` and outputs in `results/synthetic_smoke/` / `artifacts/p1_export/` are **software smoke tests only**, **not** real laboratory results or dissertation findings.
> - Real laboratory VM trials, live Ollama `qwen2.5:7b-instruct` runs, and human assessor/reviewer studies remain **pending operator execution** (see [EXPERIMENT_CHECKLIST.md](docs/EXPERIMENT_CHECKLIST.md)).

---

## 1. Research Questions

1. **RQ1 — Comparative Performance & Reliability**: How do precision, recall, F1, false discovery rate, false negatives, detection coverage, wall time, resource consumption, and repeated-trial stability of AI-assisted evidence analysis compare with manual assessment under a preregistered matched-input protocol?
2. **RQ2 — Verified Additional Findings**: To what extent do AI models identify genuinely additional, independently verified vulnerabilities beyond the manual baseline, while separating candidate novelty from adjudicated novelty and pending/unknown predictions?
3. **RQ3 — Limitations & Human Verification Effort**: What are the failure modes (invalid JSON/schema, unsupported evidence citations, hallucinated identifiers, retrieval failures, abstentions) and human verification costs (active review time, reviewer corrections, pre-/post-adjudication shifts) of each method?

---

## 2. System Architecture & Data-Flow Diagram

```mermaid
flowchart TD
    Lab["Offline Lab Exports / Synthetic Fixtures"] --> Ingest["Ingestion Validator (SHA-256, Size Limit, Secret Scan, Near-Dup Check)"]
    Ingest --> Split["Grouped Split Manifest (Disjoint by family_id, Cross-Split Leakage Check)"]
    Split -->|"Train Split Only"| Prep["Shared Feature Pipeline (ColumnTransformer: Impute + OneHot + TF-IDF)"]
    Prep --> M1["Model 1: VulnForest (One-vs-Rest RandomForest)"]
    Prep --> M2["Model 2: VulnNeural (PyTorch MLP + Masked BCE)"]
    Split -->|"Evaluated Observations"| M3["Model 3: VulnReason (Local Ollama + FAISS/NumPy RAG)"]
    Split -->|"Evaluated Observations"| R0["Control: DeterministicRuleBaseline"]
    Split -->|"Frozen Evidence + Time Budget"| Man["Manual Baseline (Locked Assessor Submission)"]
    Corpus["Versioned Defensive Corpus (CWE/NVD/OWASP Only)"] -->|"Excludes Truth & Labels"| M3
    M1 --> Raw["Immutable Raw Predictions (Append-Only SHA-256)"]
    M2 --> Raw
    M3 --> Raw
    R0 --> Raw
    Man --> Raw
    Raw --> Canon["Canonical Identity v2 Deduplication (target|snapshot|component|location|CWE)"]
    Canon --> Review["Blinded Human Review & Adjudication (Reviewer/Evaluator RBAC)"]
    Truth["Restricted Ground Truth Store"] --> Eval["Evaluation Engine & Target-Cluster Bootstrap CIs"]
    Review --> Eval
    Eval --> Export["Watermarked Exports (JSON / CSV / SHA-256 Manifest) & Research Dashboard"]
```

---

## 3. Isolated Virtual Laboratory Topology

All real-target evidence collection must occur inside an isolated host-only virtual network with no bridged adapter, NAT, or outbound internet route (enforced in software by `LabScopePolicy` and `AIPT_KILL_SWITCH=1` in [safety.py](src/aipt/safety.py)).

```mermaid
flowchart LR
    Host["Host Workstation: AIPT-RF API (127.0.0.1:8000), UI (127.0.0.1:5173), Ollama (127.0.0.1:11434)"]
    Net["Host-Only Virtual Switch (192.168.56.0/24 — NO NAT / NO Bridged / NO Gateway)"]
    Kali["Kali Assessor VM (192.168.56.10) — Manual Baseline Only"]
    DVWA["DVWA Snapshot (192.168.56.20)"]
    JS["OWASP Juice Shop Snapshot (192.168.56.21)"]
    WG["OWASP WebGoat Snapshot (192.168.56.22)"]
    MS2["Metasploitable 2 Optional (192.168.56.23)"]

    Host <-->|"Offline Evidence Export Import"| Net
    Net --- Kali
    Net --- DVWA
    Net --- JS
    Net --- WG
    Net --- MS2
```

---

## 4. Model Run Lifecycle & Blinded Review Workflow

### 4.1 Unified Run Execution State Machine (`backend/runner.py`)

```mermaid
stateDiagram-v2
    [*] --> queued: POST /runs
    queued --> running: Worker picks up job & verifies artifact SHA-256
    queued --> cancelled: POST /runs/{id}/cancel
    running --> completed: Findings & raw predictions persisted
    running --> abstained: VulnReason abstains on all observations
    running --> failed: Incompatible artifact / runtime error (sanitised)
    running --> cancelled: Cancellation requested during execution
    completed --> [*]
    abstained --> [*]
    failed --> [*]
    cancelled --> [*]
```

### 4.2 Role-Isolated Blinded Adjudication (`backend/auth.py`, `backend/routes/`)

```mermaid
sequenceDiagram
    participant Analyst as Analyst (Token)
    participant API as FastAPI + RBAC
    participant Reviewer as Blinded Reviewer (Token)
    participant GT as Restricted Ground Truth

    Analyst->>API: POST /observations/import & POST /runs
    API-->>Analyst: 201 Created (run_id)
    Analyst->>API: GET /ground-truth
    API-->>Analyst: 403 Forbidden (Role Isolation)
    Reviewer->>API: GET /runs/{id}/findings
    API-->>Reviewer: Findings with model_identity="blinded"
    Reviewer->>API: POST /findings/{id}/reviews (decision, rationale, active_seconds)
    API-->>Reviewer: 201 Created (Append-Only Review)
    Reviewer->>GT: GET /experiments/{id}/metrics & /export
    GT-->>Reviewer: Adjudicated RQ1/RQ2/RQ3 Metrics + CSV/JSON
```

---

## 5. Verified Automated Test Coverage (Software Engineering)

The chart below reflects **actual observed automated test counts** (`42 passed` in `pytest -v`, exit `0` — these are software verification test counts, **not** model accuracy scores).

```mermaid
xychart-beta
    title "Verified Automated Tests by Module (Total = 42 Passed)"
    x-axis ["Schemas", "Ingest/Split", "VulnForest", "Eval Invariants", "Security/Repro", "VulnReason", "VulnNeural", "Lab/Safety", "API E2E"]
    y-axis "Passing Tests" 0 --> 10
    bar [9, 6, 6, 5, 5, 4, 3, 3, 1]
```

---

## 6. Model Specifications & Controls

| Component | Implementation | Key Parameters & Safeguards | Source |
| :--- | :--- | :--- | :--- |
| **VulnForest** | `sklearn` `ColumnTransformer` + One-vs-Rest `RandomForestClassifier` | `n_estimators=200`, `max_depth=20`, `min_samples_split=5`, `class_weight="balanced"`, `seed=42`; train-only fit; unknown label masking; validation tuning & calibration; single-class abstention; `permutation_importance.json`; SHA-256 verified `.joblib` | [train_forest.py](src/aipt/train_forest.py) |
| **VulnNeural** | PyTorch `VulnMLP` (`input -> 128 -> ReLU -> Dropout(0.2) -> 64 -> ReLU -> Dropout(0.2) -> K`) | `masked_bce_with_logits_loss` (masks `UNKNOWN`), train-only `pos_weight`, `AdamW(lr=0.001)`, `batch_size=32`, `max_epochs=100`, `patience=10`; CPU default / optional GPU; resource & curve logging; SHA-256 `.pt` & `.joblib` | [train_neural.py](src/aipt/train_neural.py) |
| **VulnReason** | Local Ollama (`qwen2.5:7b-instruct`) + Vector RAG (`FAISS IndexFlatIP` / NumPy fallback) | `temperature=0.0`, `top_k=5`, `chunk_size=800`, `overlap=120`; `CorpusIsolationError` blocks truth/labels; `<UNTRUSTED_EVIDENCE>` delimiters; strict JSON & citation/doc-ID validation; `confidence=None`; `--retrieval-off` ablation | [rag.py](src/aipt/rag.py), [inference.py](src/aipt/inference.py) |
| **Rule Control** | `DeterministicRuleBaseline` | Non-AI structural/lexical rules; abstains when no rule matches | [features.py](src/aipt/features.py) |

---

## 7. Canonical Identity v2 & Evaluation Semantics

- **Canonical Identity v2** ([schemas.py](src/aipt/schemas.py)): `target_alias | snapshot_id | component | location | CWE` (`identity_version="2.0.0"`), with POSIX path normalization and `location_aliases`.
- **Adjudication States**: `confirmed_present` (`TP`), `confirmed_absent` (`FP`), `pending_review` (unmatched predictions—**never** automatically `FP`), `disputed`, and `unassessable`.
- **Mathematical Definitions** ([evaluate.py](src/aipt/evaluate.py)):
  - $\text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP}}$ (adjudicated; `null` if denominator is `0`)
  - $\text{Candidate Precision Lower Bound} = \frac{\text{TP}}{\text{TP} + \text{FP} + \text{Pending}}$
  - $\text{Recall} = \text{Coverage} = \frac{\text{TP}}{\text{TP} + \text{FN}} \in [0, 1]$
  - $\text{Candidate Output Rate} = \frac{\text{Unique Active Predictions}}{\text{Observations}}$ (reported separately; may exceed `1.0`)
  - **RQ2 Novelty**: Separates `candidate_novelty_count`, `verified_additional_count`, `pending_novelty_count`, and `false_additional_count`.
  - **Statistics** ([statistics.py](src/aipt/statistics.py)): Target-cluster bootstrap CIs, Holm-Bonferroni correction, Cohen's $\kappa$ inter-rater agreement, and sample-size guard refusing p-values when independent target families $n < 6$.

---

## 8. Setup, CLI, API, and Dashboard Usage

### 8.1 Environment Setup
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[ml,dev]"

Copy-Item .env.example .env
python scripts/generate_tokens.py
# Paste the 3 generated AIPT_ANALYST_TOKEN, AIPT_REVIEWER_TOKEN, AIPT_EVALUATOR_TOKEN values into .env
```

### 8.2 Verification & Synthetic Smoke Pipeline
```powershell
# Run full test suite (42 tests)
pytest -v

# End-to-end CLI workflow (synthetic smoke fixtures)
$env:PYTHONPATH = "src;."
python -m aipt.cli import --observations data/fixtures/synthetic_observations.json --labels data/fixtures/synthetic_labels.json --out data/processed
python -m aipt.cli split --observations data/processed/observations.json --seed 42 --out data/splits/split_manifest.json
python -m aipt.cli train --model forest --observations data/processed/observations.json --labels data/processed/labels.json --split data/splits/split_manifest.json --seed 42 --out artifacts/run_forest
python -m aipt.cli train --model neural --observations data/processed/observations.json --labels data/processed/labels.json --split data/splits/split_manifest.json --seed 42 --out artifacts/run_neural
python -m aipt.cli build-index --corpus data/fixtures/synthetic_knowledge/cwe_reference.json --out artifacts/rag_index
python -m aipt.cli predict --model forest --observations data/processed/observations.json --artifact-dir artifacts/run_forest --out artifacts/predictions
python -m aipt.cli predict --model neural --observations data/processed/observations.json --artifact-dir artifacts/run_neural --out artifacts/predictions
python -m aipt.cli predict --model rules  --observations data/processed/observations.json --out artifacts/predictions
python -m aipt.cli predict --model rag    --observations data/processed/observations.json --artifact-dir artifacts/rag_index --out artifacts/predictions
python scripts/export_results.py --predictions-dir artifacts/predictions --ground-truth data/fixtures/synthetic_ground_truth.json --observations data/processed/observations.json --out artifacts/export
```

### 8.3 Local API & Dashboard
```powershell
# Terminal 1: Backend API (http://127.0.0.1:8000)
$env:PYTHONPATH = "src;."
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

# Terminal 2: Frontend Dashboard (http://127.0.0.1:5173)
cd frontend
npm ci
npm run dev
```

---

## 9. Documentation Index

- **Academic & Completion Reports**: [ACADEMIC_PROJECT_REPORT.md](docs/ACADEMIC_PROJECT_REPORT.md), [COMPLETION_REPORT.md](docs/COMPLETION_REPORT.md), [IMPLEMENTATION_PROGRESS.md](IMPLEMENTATION_PROGRESS.md)
- **Audits & RCA**: [REPOSITORY_GAP_AUDIT.md](docs/REPOSITORY_GAP_AUDIT.md), [IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md), [PHASE1_RCA.md](docs/PHASE1_RCA.md)
- **Protocols & Checklists**: [LAB_PROTOCOL.md](docs/LAB_PROTOCOL.md), [DATASET_CARD.md](docs/DATASET_CARD.md), [ASSESSOR_PROTOCOL.md](docs/ASSESSOR_PROTOCOL.md), [TEST_MATRIX.md](docs/TEST_MATRIX.md), [EXPERIMENT_CHECKLIST.md](docs/EXPERIMENT_CHECKLIST.md), [DISSERTATION_RESULT_TEMPLATE.md](docs/DISSERTATION_RESULT_TEMPLATE.md)
- **Core Specifications**: [MASTER_PROMPT.md](MASTER_PROMPT.md), [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md), [EVALUATION.md](EVALUATION.md), [STATISTICAL_ANALYSIS.md](STATISTICAL_ANALYSIS.md), [SECURITY.md](SECURITY.md)
