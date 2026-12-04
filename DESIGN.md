# UI & Dashboard Design Specification

## Table of Contents

- [1. Design Principles & Palette](#1-design-principles-&-palette)
- [2. Dashboard Views & Demo Mode](#2-dashboard-views-&-demo-mode)
- [3. Accessibility & Responsiveness](#3-accessibility-&-responsiveness)

## 1. Design Principles & Palette

Dark academic cybersecurity theme defined in `frontend/src/index.css` using high-contrast navy (`#0b1120`), slate (`#1e293b`), purple (`#a855f7`), sky (`#38bdf8`), and crisp white (`#f8fafc`) surfaces.

## 2. Dashboard Views & Demo Mode

`frontend/src/App.tsx` provides 14 views including Lab Control, Evidence, Model Registry, Manual Baseline, Human Review, RQ1–RQ3, and an explicit **Demo Mode** displaying a persistent `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE` banner.

## 3. Accessibility & Responsiveness

Semantic `<aside>`, `<main>`, `<section>`, `aria-labelledby`, `role="status"`, and `role="alert"` landmarks ensure screen-reader clarity and responsive layout.

## Related Documentation

- `frontend/src/App.tsx`
- `frontend/src/index.css`
