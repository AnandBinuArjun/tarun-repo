"""Validation tests for the LLM-only presentation evaluation and deliverables suite."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from openpyxl import load_workbook


def test_llm_presentation_numerical_consistency() -> None:
    eval_dir = Path("results/presentation_evaluation")
    s = json.loads((eval_dir / "summary.json").read_text(encoding="utf-8"))
    assert s["positive_count"] == 20
    assert s["control_count"] == 12
    assert s["provenance"].startswith("SCENARIO_BASED_PRESENTATION")

    for actor_m in (s["human"]["metrics"], s["deterministic_baseline"]["metrics"]):
        assert actor_m["tp"] + actor_m["fn"] == 20
        assert actor_m["tn"] + actor_m["fp"] == 12
        assert actor_m["precision"] == round(actor_m["tp"] / (actor_m["tp"] + actor_m["fp"]), 4)
        assert actor_m["recall"] == round(actor_m["tp"] / (actor_m["tp"] + actor_m["fn"]), 4)

    for key in ("qwen", "llama", "mistral"):
        trials = json.loads((eval_dir / "five_trial_results" / f"{key}_five_trials.json").read_text(encoding="utf-8"))
        assert len(trials) == 5
        for tr in trials:
            assert tr["tp"] + tr["fn"] == 20
            assert tr["tn"] + tr["fp"] == 12
            assert tr["precision"] == round(tr["tp"] / (tr["tp"] + tr["fp"]), 4)


def test_20_diagrams_and_35_charts_exist() -> None:
    arch = Path("results/presentation_evaluation/architecture")
    charts = Path("results/presentation_evaluation/charts")
    assert len(list(arch.glob("*.mmd"))) == 20
    assert len(list(arch.glob("*.svg"))) == 20
    assert len(list(arch.glob("*.png"))) == 20
    assert len(list(charts.glob("*.png"))) == 35
    assert len(list(charts.glob("*.svg"))) == 35
    assert len(list(charts.glob("*.pdf"))) == 35


def test_deliverables_pptx_docx_xlsx_and_viva() -> None:
    d = Path("deliverables")
    for fname in [
        "AIPT_RF_COMPLETE_ACADEMIC_REPORT.md",
        "AIPT_RF_COMPLETE_ACADEMIC_REPORT.docx",
        "AIPT_RF_COMPLETE_ACADEMIC_REPORT.pdf",
        "AIPT_RF_EXPERIMENTAL_COMPARISON.xlsx",
        "AIPT_RF_ARCHITECTURE_REPORT.pdf",
        "AIPT_RF_EXECUTION_TIME_REPORT.pdf",
        "AIPT_RF_DETERMINISTIC_VERIFICATION_REPORT.pdf",
        "AIPT_RF_PRESENTATION.pptx",
        "VIVA_QUESTIONS_AND_ANSWERS.pdf",
    ]:
        p = d / fname
        assert p.exists() and p.stat().st_size > 0, f"Missing: {p}"

    with zipfile.ZipFile(d / "AIPT_RF_COMPLETE_ACADEMIC_REPORT.docx", "r") as zf:
        assert "word/document.xml" in zf.namelist()

    with zipfile.ZipFile(d / "AIPT_RF_PRESENTATION.pptx", "r") as zf:
        slides = [n for n in zf.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        notes = [n for n in zf.namelist() if n.startswith("ppt/notesSlides/notesSlide") and n.endswith(".xml")]
        assert len(slides) == 30
        assert len(notes) == 30

    wb = load_workbook(d / "AIPT_RF_EXPERIMENTAL_COMPARISON.xlsx", data_only=False)
    assert "ExecutiveSummary" in wb.sheetnames
    assert str(wb["ExecutiveSummary"]["F3"].value).startswith("=")

    viva_md = (Path("results/presentation_evaluation/reports/VIVA_QUESTIONS_AND_ANSWERS.md")).read_text(encoding="utf-8")
    assert viva_md.count("### Q") >= 75
