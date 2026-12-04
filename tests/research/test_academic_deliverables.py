"""Validation tests for generated architecture diagrams, 25 charts, reports, DOCX, PPTX, and Viva Q&As."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from scripts.generate_academic_deliverables import PROVENANCE


def test_demo_study_metrics_consistency() -> None:
    demo_dir = Path("results/demo_study")
    summary = json.loads((demo_dir / "summary.json").read_text(encoding="utf-8"))
    assert summary["provenance"] == PROVENANCE
    assert summary["scenario_count"] == 20
    assert summary["control_count"] == 12

    m_man = summary["metrics"]["manual"]
    assert round(m_man["tp"] / (m_man["tp"] + m_man["fp"]), 4) == m_man["precision"]
    assert round(m_man["tp"] / (m_man["tp"] + m_man["fn"]), 4) == m_man["recall"]

    for sub in ("vulnforest", "vulnneural", "vulnreason"):
        runs = json.loads((demo_dir / sub / "runs.json").read_text(encoding="utf-8"))["runs"]
        assert len(runs) == 5
        for r in runs:
            assert r["tp"] + r["fn"] == 20
            assert r["precision"] == round(r["tp"] / (r["tp"] + r["fp"]), 4)
            assert r["recall"] == round(r["tp"] / (r["tp"] + r["fn"]), 4)


def test_architecture_diagrams_and_charts_exist() -> None:
    arch_dir = Path("results/demo_study/architecture")
    assert (arch_dir / "SYSTEM_ARCHITECTURE.pdf").exists()
    assert len(list(arch_dir.glob("*.mmd"))) == 15
    assert len(list(arch_dir.glob("*.svg"))) == 15
    assert len(list(arch_dir.glob("*.png"))) == 15

    charts_dir = Path("results/demo_study/charts")
    assert len(list(charts_dir.glob("*.png"))) >= 25
    assert len(list(charts_dir.glob("*.svg"))) >= 25
    assert len(list(charts_dir.glob("*.pdf"))) >= 25


def test_reports_docx_pptx_and_viva_valid() -> None:
    rep_dir = Path("results/demo_study/reports")
    pres_dir = Path("results/demo_study/presentation")
    for fname in [
        "HUMAN_PENTEST_REPORT.pdf",
        "VULNFOREST_PENTEST_REPORT.pdf",
        "VULNNEURAL_PENTEST_REPORT.pdf",
        "VULNREASON_PENTEST_REPORT.pdf",
        "COMPARATIVE_ANALYSIS_REPORT.pdf",
        "EXECUTION_TIME_REPORT.pdf",
        "STATISTICAL_ANALYSIS_REPORT.pdf",
        "RESEARCH_METHODOLOGY.pdf",
        "FINAL_ACADEMIC_REPORT.md",
        "FINAL_ACADEMIC_REPORT.pdf",
        "FINAL_ACADEMIC_REPORT.docx",
        "VIVA_PREPARATION.md",
    ]:
        p = rep_dir / fname
        assert p.exists() and p.stat().st_size > 0, f"Missing or empty: {p}"

    with zipfile.ZipFile(rep_dir / "FINAL_ACADEMIC_REPORT.docx", "r") as zf:
        assert "word/document.xml" in zf.namelist()

    pptx_p = pres_dir / "PROJECT_PRESENTATION.pptx"
    assert pptx_p.exists()
    with zipfile.ZipFile(pptx_p, "r") as zf:
        slides = [n for n in zf.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        notes = [n for n in zf.namelist() if n.startswith("ppt/notesSlides/notesSlide") and n.endswith(".xml")]
        assert len(slides) == 25
        assert len(notes) == 25

    viva_text = (rep_dir / "VIVA_PREPARATION.md").read_text(encoding="utf-8")
    assert viva_text.count("### Q") >= 50
