# Chapter 8 — Comparative Analysis

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`

## 1. Overview

| Assessment phase | Human | VulnForest | VulnNeural | VulnReason |
| :--- | ---: | ---: | ---: | ---: |
| Shared evidence acquisition (s) | 380.0 | 12.5 | 12.5 | 12.5 |
| Model training (s) | 0.0 | 0.3531 | 3.391 | 0.0 |
| Inference / analysis (s) | 1590.0 | 0.1276 | 0.299 | 25.5986 |
| Human verification / reporting (s) | 170.0 | 936.96 | 1148.16 | 811.0 |
| Total workflow duration (s) | 2140.0 | 949.94 | 1164.35 | 849.1 |
| Time saving vs Human (%) | 0.0% | 55.61% | 45.59% | 60.32% |

## 2. Technical Analysis

Every metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.
