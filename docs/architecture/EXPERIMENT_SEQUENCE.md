# Experimental Execution Sequence

## Table of Contents

- [1. Overview](#1-overview)
- [2. Architecture Diagram](#2-architecture-diagram)
- [3. Implementation Mapping](#3-implementation-mapping)

## 1. Overview

Sequential workflow from preflight & snapshot hashing through manual baseline, 5-seed AI trials, and blinded adjudication.

## 2. Architecture Diagram

```mermaid
sequenceDiagram
  Operator->>Lab: Verify Containment & Snapshot
  Operator->>Dataset: Freeze Observations & Split
  Assessor->>API: Timed Manual Baseline + Lock
  API->>Models: Run VulnForest, VulnNeural, VulnReason (5 seeds)
  Reviewer->>API: Blinded Verification
  API->>Reports: Generate RQ1, RQ2, RQ3 & Stats
```

Rendered SVG/PNG: `results/demo_study/architecture/15_experimental_sequence.png`

## 3. Implementation Mapping

Verified against `src/aipt/`, `backend/`, `migrations/`, and `frontend/`.

## Related Documentation

- `ARCHITECTURE.md`
- `results/demo_study/architecture/15_experimental_sequence.mmd`
