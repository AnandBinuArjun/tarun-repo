# Reproducibility Specification

## Table of Contents

- [1. Environment & Seeds](#1-environment-&-seeds)
- [2. Fingerprints & Checklists](#2-fingerprints-&-checklists)

## 1. Environment & Seeds

- **OS / Python**: Windows 11 / Ubuntu 24.04 CI, Python `3.12`.
- **Seeds**: `[42, 101, 202, 303, 404]`.
- **Test Suite**: `65/65` passing.

## 2. Fingerprints & Checklists

Every dataset split, model artifact, manual baseline lock, and demo study manifest (`results/demo_study/manifest.json`) records deterministic SHA-256 digests.

## Related Documentation

- `results/demo_study/manifest.json`
- `docs/EXPERIMENT_EXECUTION_GUIDE.md`
