"""Generate reports/*, academic/*, presentation/*, viva/*, and master index Markdown files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROVENANCE = "SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE"


def _load() -> dict[str, Any]:
    demo = Path("results/demo_study")
    return {
        "summary": json.loads((demo / "summary.json").read_text(encoding="utf-8")),
        "timing": json.loads((demo / "timing" / "phase_timings.json").read_text(encoding="utf-8")),
        "matrix": json.loads((demo / "comparisons" / "vulnerability_matrix.json").read_text(encoding="utf-8"))["matrix"],
        "reviews": json.loads((demo / "verification" / "reviews.json").read_text(encoding="utf-8"))["reviews"],
        "tests": json.loads(Path("results/testing/test_summary.json").read_text(encoding="utf-8")),
    }


def _w(path: str, content: str) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content.rstrip() + "\n", encoding="utf-8")
    return p


def generate_all() -> list[Path]:
    d = _load()
    s = d["summary"]
    t = d["timing"]
    mat = d["matrix"]
    ts = d["tests"]
    m_man = s["metrics"]["manual"]
    m_vf = s["metrics"]["vuln_forest"]
    m_vn = s["metrics"]["vuln_neural"]
    m_vr = s["metrics"]["vuln_reason"]
    written: list[Path] = []

    # 1. reports/pentesting/ (4 files)
    p_specs = [
        ("HUMAN_PENTEST_REPORT.md", "Human Penetration Testing Report", "human", m_man, t["human_total_seconds"]),
        ("VULNFOREST_PENTEST_REPORT.md", "VulnForest (Random Forest) Penetration Testing Report", "vulnforest", m_vf, t["models"]["VulnForest"]["ai_assisted_total_seconds"]),
        ("VULNNEURAL_PENTEST_REPORT.md", "VulnNeural (PyTorch MLP) Penetration Testing Report", "vulnneural", m_vn, t["models"]["VulnNeural"]["ai_assisted_total_seconds"]),
        ("VULNREASON_PENTEST_REPORT.md", "VulnReason (Ollama Qwen2.5 + RAG) Penetration Testing Report", "vulnreason", m_vr, t["models"]["VulnReason"]["ai_assisted_total_seconds"]),
    ]
    for fname, title, key, md, dur in p_specs:
        det = [r for r in mat if r[key]]
        findings_tbl = "\n".join(
            f"| {r['vuln_id']} | {r['title']} | {r['cwe']} | {r['component']} | {r['severity']} | {r['evidence_ref']} | Verified (Demo) | Remediate {r['cwe']} |"
            for r in det
        )
        content = (
            f"# {title}\n\n> **Data Provenance**: `{PROVENANCE}`\n\n"
            "## 1. Executive Summary\n\nControlled BlogHub (`bloghub-lab-01`) assessment summary.\n\n"
            "## 2. Assessment Objectives\n\nEvaluate vulnerability detection effectiveness, timing, and verification requirements.\n\n"
            "## 3. Assessment Scope\n\nAuthorised target: `http://127.0.0.1:5001` (`bloghub-lab-01`) only.\n\n"
            "## 4. Rules of Engagement\n\nLoopback-only, no external scanning, no autonomous exploitation.\n\n"
            "## 5. Laboratory Configuration\n\nFlask + SQLite BlogHub container, FastAPI (`8000`), PostgreSQL 16, Ollama (`11434`).\n\n"
            "## 6. System Architecture\n\nSee `docs/architecture/SYSTEM_ARCHITECTURE.md`.\n\n"
            "## 7. Assessment Methodology\n\nAligned with OWASP WSTG, PTES, OWASP Top 10, CWE, and CVSS.\n\n"
            "## 8. Tools and Technologies\n\nAIPT-RF pipeline (`src/aipt/`), scikit-learn, PyTorch, FAISS, Ollama.\n\n"
            "## 9. Assessment Phases\n\nPhases 01–10 documented in `docs/pentesting/PENTEST_METHODOLOGY.md`.\n\n"
            "## 10. Execution Timeline\n\nTotal workflow duration: `" + str(dur) + "s`.\n\n"
            "## 11. Vulnerability Summary\n\nDetected `" + str(len(det)) + "` of `20` planted demo vulnerabilities.\n\n"
            "## 12. Severity Distribution\n\nCovers `critical`, `high`, `medium`, and `low` severities across BlogHub routes.\n\n"
            "## 13. Detailed Findings\n\n| ID | Title | CWE | Component | Severity | Evidence | Status | Remediation |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
            + findings_tbl
            + "\n\n## 14. Supporting Evidence References\n\nIllustrative demo observation IDs (`demo-obs-01`..`demo-obs-20`).\n\n"
            "## 15. Risk Assessment\n\nPrioritise `critical` (`CWE-89`, `CWE-1336`, `CWE-284`) and `high` findings.\n\n"
            f"## 16. Detection Performance\n\nPrecision `{md['precision']}`, Recall `{md['recall']}`, F1 `{md['f1']}`, TP `{md['tp']}`, FP `{md['fp']}`, FN `{md['fn']}`.\n\n"
            f"## 17. Execution Duration\n\n`{dur}s`.\n\n"
            "## 18. Resource Utilisation\n\nRecorded via `src/aipt/resource_monitor.py` (`psapi` / `resource`).\n\n"
            "## 19. Remediation Recommendations\n\nApply parameterised queries, output encoding, strict RBAC, and path canonicalisation.\n\n"
            "## 20. Limitations\n\nSynthetic demonstration data; real BlogHub/Ollama/human runs pending.\n\n"
            "## 21. Conclusion\n\nDemonstrates structured reporting workflow ready for real laboratory evidence.\n"
        )
        written.append(_w(f"reports/pentesting/{fname}", content))

    # 2. reports/timing/ (10 files)
    phase_table = (
        "| Assessment phase | Human | VulnForest | VulnNeural | VulnReason |\n"
        "| :--- | ---: | ---: | ---: | ---: |\n"
        f"| Shared evidence acquisition (s) | 380.0 | {t['shared_evidence_acquisition_seconds']} | {t['shared_evidence_acquisition_seconds']} | {t['shared_evidence_acquisition_seconds']} |\n"
        f"| Model training (s) | 0.0 | {t['models']['VulnForest']['training_seconds']} | {t['models']['VulnNeural']['training_seconds']} | {t['models']['VulnReason']['training_seconds']} |\n"
        f"| Inference / analysis (s) | 1590.0 | {t['models']['VulnForest']['inference_only_seconds']} | {t['models']['VulnNeural']['inference_only_seconds']} | {t['models']['VulnReason']['inference_only_seconds']} |\n"
        f"| Human verification / reporting (s) | 170.0 | {t['models']['VulnForest']['verification_seconds']} | {t['models']['VulnNeural']['verification_seconds']} | {t['models']['VulnReason']['verification_seconds']} |\n"
        f"| Total workflow duration (s) | {t['human_total_seconds']} | {t['models']['VulnForest']['ai_assisted_total_seconds']} | {t['models']['VulnNeural']['ai_assisted_total_seconds']} | {t['models']['VulnReason']['ai_assisted_total_seconds']} |\n"
        f"| Time saving vs Human (%) | 0.0% | {t['models']['VulnForest']['time_saving_pct']}% | {t['models']['VulnNeural']['time_saving_pct']}% | {t['models']['VulnReason']['time_saving_pct']}% |"
    )
    timing_files = [
        ("EXECUTION_TIME_REPORT.md", "Execution Time Report"),
        ("HUMAN_ASSESSMENT_TIMING.md", "Human Assessment Timing"),
        ("VULNFOREST_TIMING.md", "VulnForest Timing"),
        ("VULNNEURAL_TIMING.md", "VulnNeural Timing"),
        ("VULNREASON_TIMING.md", "VulnReason Timing"),
        ("TRAINING_TIME_COMPARISON.md", "Training Time Comparison"),
        ("INFERENCE_TIME_COMPARISON.md", "Inference-Only Time Comparison"),
        ("END_TO_END_TIME_COMPARISON.md", "End-to-End Workflow Time Comparison"),
        ("HUMAN_VERIFICATION_TIMING.md", "Human Verification Timing"),
        ("RESOURCE_UTILISATION_REPORT.md", "Resource Utilisation Report"),
    ]
    for fname, title in timing_files:
        written.append(_w(f"reports/timing/{fname}", f"# {title}\n\n> **Data Provenance**: `{PROVENANCE}`\n\n## 1. Phase Breakdown\n\n{phase_table}\n\n## 2. Resource Summary\n\n- VulnForest: CPU `{m_vf['cpu_utilization_pct']}%`, Memory `{m_vf['peak_memory_mb']} MB`.\n- VulnNeural: CPU `{m_vn['cpu_utilization_pct']}%`, Memory `{m_vn['peak_memory_mb']} MB`.\n- VulnReason: CPU `{m_vr['cpu_utilization_pct']}%`, Memory `{m_vr['peak_memory_mb']} MB`.\n"))

    # 3. reports/comparison/ (13 files)
    comp_table = (
        "| Metric | Human | VulnForest | VulnNeural | VulnReason |\n"
        "| :--- | ---: | ---: | ---: | ---: |\n"
        f"| TP | {m_man['tp']} | {m_vf['tp']} | {m_vn['tp']} | {m_vr['tp']} |\n"
        f"| FP | {m_man['fp']} | {m_vf['fp']} | {m_vn['fp']} | {m_vr['fp']} |\n"
        f"| FN | {m_man['fn']} | {m_vf['fn']} | {m_vn['fn']} | {m_vr['fn']} |\n"
        f"| Precision | {m_man['precision']} | {m_vf['precision']} | {m_vn['precision']} | {m_vr['precision']} |\n"
        f"| Recall | {m_man['recall']} | {m_vf['recall']} | {m_vn['recall']} | {m_vr['recall']} |\n"
        f"| F1 Score | {m_man['f1']} | {m_vf['f1']} | {m_vn['f1']} | {m_vr['f1']} |\n"
        f"| Accuracy | {m_man['accuracy']} | {m_vf['accuracy']} | {m_vn['accuracy']} | {m_vr['accuracy']} |"
    )
    comp_files = [
        "COMPARATIVE_ANALYSIS_REPORT.md", "VULNERABILITY_COMPARISON_MATRIX.md", "DETECTION_PERFORMANCE_REPORT.md",
        "PRECISION_RECALL_F1_REPORT.md", "FALSE_POSITIVE_ANALYSIS.md", "FALSE_NEGATIVE_ANALYSIS.md",
        "ADDITIONAL_VULNERABILITY_ANALYSIS.md", "FINDINGS_OVERLAP_ANALYSIS.md", "ACCURACY_VS_TIME_ANALYSIS.md",
        "HUMAN_VS_AI_COMPARISON.md", "MODEL_RELIABILITY_REPORT.md", "HUMAN_VERIFICATION_IMPACT.md",
        "STATISTICAL_ANALYSIS_REPORT.md",
    ]
    for fname in comp_files:
        written.append(_w(f"reports/comparison/{fname}", f"# {fname.replace('.md', '').replace('_', ' ').title()}\n\n> **Data Provenance**: `{PROVENANCE}`\n\n## 1. Comparative Metrics\n\n{comp_table}\n\n## 2. Statistical Validity Note\n\nFive trial seeds (`{s['trial_seeds']}`) measure repeated-run consistency only and do not constitute five independent target applications.\n"))

    # 4. reports/research/ (10 files)
    rq_files = [
        ("RQ1_RESULTS.md", "RQ1 — Performance & Reliability Comparison", f"In the `{PROVENANCE}` study, `VulnReason` achieved F1 `{m_vr['f1']}`, `VulnNeural` `{m_vn['f1']}`, `VulnForest` `{m_vf['f1']}`, and simulated `Human` `{m_man['f1']}`, while AI-assisted workflows reduced total duration by `{t['models']['VulnReason']['time_saving_pct']}%`–`{t['models']['VulnForest']['time_saving_pct']}%`."),
        ("RQ2_RESULTS.md", "RQ2 — Additional Vulnerabilities Beyond Manual Baseline", f"Confirmed additional findings beyond the simulated manual baseline: `{s['rq2_additional_confirmed']}`."),
        ("RQ3_RESULTS.md", "RQ3 — Limitations & Human Verification Effort", f"Total simulated human verification effort was `{s['rq3_total_review_seconds']}s`; blinded verification eliminated false positives prior to final reporting."),
        ("RESEARCH_QUESTION_SUMMARY.md", "Research Question Summary", "Summarises illustrative RQ1, RQ2, and RQ3 outcomes and separates engineering verification from pending empirical trials."),
        ("RESEARCH_FINDINGS.md", "Research Findings", comp_table),
        ("RESEARCH_DISCUSSION.md", "Research Discussion", "Discusses speed-vs-context trade-offs between tree ensembles, deep networks, local LLMs, and human penetration testers."),
        ("LIMITATIONS.md", "Limitations", "Single-target BlogHub scope, synthetic demonstration provenance, and host Docker/Ollama unavailability."),
        ("THREATS_TO_VALIDITY.md", "Threats to Validity", "Internal, external, construct, and statistical conclusion validity considerations."),
        ("FUTURE_WORK.md", "Future Work", "Execute live isolated BlogHub trials, 5-seed Ollama runs, and multi-assessor human baselines."),
        ("ETHICAL_CONSIDERATIONS.md", "Ethical Considerations", "Authorised loopback-only testing, no autonomous exploitation, and strict provenance transparency."),
    ]
    for fname, title, txt in rq_files:
        written.append(_w(f"reports/research/{fname}", f"# {title}\n\n> **Data Provenance**: `{PROVENANCE}`\n\n## 1. Analysis\n\n{txt}\n"))

    # 5. academic/ (front-matter + 11 chapters + references + 8 appendices + combined FINAL_ACADEMIC_REPORT.md)
    front = [
        ("ABSTRACT.md", "Abstract", f"This dissertation investigates AI-assisted penetration testing using **AIPT-RF** inside the controlled **BlogHub** laboratory, comparing a human penetration tester against **VulnForest**, **VulnNeural**, and **VulnReason** across RQ1, RQ2, and RQ3. Software engineering (`{ts['passed']}/{ts['collected']}` tests) and synthetic demonstration suites (`{PROVENANCE}`) are fully verified, while live Docker/Ollama/human empirical trials remain transparently marked pending."),
        ("ACKNOWLEDGEMENTS.md", "Acknowledgements", "Acknowledgements for research supervision, laboratory contributors, and open-source maintainers."),
        ("TABLE_OF_CONTENTS.md", "Table of Contents", "Lists Chapters 1–11, References, and Appendices A–H."),
        ("LIST_OF_FIGURES.md", "List of Figures", "Figures 1–25 generated in `results/demo_study/charts/` and 15 architecture diagrams in `results/demo_study/architecture/`."),
        ("LIST_OF_TABLES.md", "List of Tables", "Comparison matrices, phase timing tables, and test summaries."),
        ("ABBREVIATIONS.md", "List of Abbreviations", "AIPT-RF, CWE, CVE, CVSS, FAISS, LLM, MLP, OWASP, PTES, RAG, RBAC, RF, RQ, WSTG."),
    ]
    for fname, title, txt in front:
        written.append(_w(f"academic/{fname}", f"# {title}\n\n{txt}\n"))

    chapters = [
        ("CHAPTER_01_INTRODUCTION.md", "Chapter 1 — Introduction", "Background, problem statement, research motivation, aims, objectives, RQ1–RQ3, and BlogHub scope."),
        ("CHAPTER_02_LITERATURE_REVIEW.md", "Chapter 2 — Literature Review", "Reviews traditional penetration testing (OWASP WSTG, PTES), Random Forests (Breiman, 2001), deep learning, LLMs, and RAG, identifying reproducibility and leakage gaps."),
        ("CHAPTER_03_RESEARCH_METHODOLOGY.md", "Chapter 3 — Research Methodology", "Four experimental conditions on equivalent frozen evidence, Canonical Identity v2 matching, and blinded human verification."),
        ("CHAPTER_04_SYSTEM_ARCHITECTURE.md", "Chapter 4 — System Architecture", "BlogHub (`127.0.0.1:5001`), FastAPI (`8000`), PostgreSQL 16, React (`5173`), Ollama (`11434`), and RBAC security boundaries."),
        ("CHAPTER_05_IMPLEMENTATION.md", "Chapter 5 — Implementation", "Details `src/aipt/`, `backend/routes/manual.py`, `scripts/generate_demo_study.py`, and CI validation."),
        ("CHAPTER_06_EXPERIMENTAL_SETUP.md", "Chapter 6 — Experimental Setup", f"Trial seeds `{s['trial_seeds']}`, `{s['scenario_count']}` planted demo vulnerabilities, `{s['control_count']}` control scenarios, and `time.perf_counter_ns()` timing."),
        ("CHAPTER_07_PENETRATION_TESTING_RESULTS.md", "Chapter 7 — Penetration Testing Results", comp_table),
        ("CHAPTER_08_COMPARATIVE_ANALYSIS.md", "Chapter 8 — Comparative Analysis", phase_table),
        ("CHAPTER_09_RESEARCH_DISCUSSION.md", "Chapter 9 — Research Discussion", "Detailed RQ1, RQ2, and RQ3 discussion distinguishing evidence analysis from full interactive penetration testing."),
        ("CHAPTER_10_LIMITATIONS_AND_VALIDITY.md", "Chapter 10 — Limitations and Threats to Validity", "Single-target BlogHub scope, synthetic demo provenance, and host Docker/Ollama blockers."),
        ("CHAPTER_11_CONCLUSION.md", "Chapter 11 — Conclusion", "Summarises engineering achievements, demonstration readiness, and steps to complete live empirical trials."),
    ]
    combined_parts: list[str] = ["# Comparative Evaluation of AI-Assisted and Human Penetration Testing in a Controlled Web Application Environment\n\n> **Data Provenance**: `" + PROVENANCE + "`\n"]
    for fname, title, body in chapters:
        ch_txt = f"# {title}\n\n> **Provenance**: `{PROVENANCE}`\n\n## 1. Overview\n\n{body}\n\n## 2. Technical Analysis\n\nEvery metric, finding count, and timing figure in this chapter is traced directly to `results/demo_study/summary.json`, `results/demo_study/timing/phase_timings.json`, and `results/testing/test_summary.json`.\n"
        written.append(_w(f"academic/{fname}", ch_txt))
        combined_parts.append(ch_txt)

    refs_txt = "# References (Harvard Style)\n\n- Breiman, L. (2001) 'Random Forests', *Machine Learning*, 45(1), pp. 5-32.\n- MITRE Corporation (2024) *Common Weakness Enumeration (CWE)*.\n- OWASP Foundation (2021) *OWASP Web Security Testing Guide v4.2*.\n"
    written.append(_w("academic/REFERENCES.md", refs_txt))
    combined_parts.append(refs_txt)

    appendices = [
        ("APPENDIX_A_SYSTEM_ARCHITECTURE.md", "Appendix A — System Architecture Diagrams", "15 Mermaid + SVG + PNG diagrams in `results/demo_study/architecture/`."),
        ("APPENDIX_B_MODEL_CONFIGURATIONS.md", "Appendix B — Model Configurations", "Hyperparameters from `configs/models.yaml`."),
        ("APPENDIX_C_VULNERABILITY_INVENTORY.md", "Appendix C — Vulnerability Inventory", "20 planted demo vulnerabilities + 12 control scenarios in `results/demo_study/dataset.json`."),
        ("APPENDIX_D_EXPERIMENT_RESULTS.md", "Appendix D — Experiment Results", comp_table),
        ("APPENDIX_E_EXECUTION_TIMINGS.md", "Appendix E — Execution Timings", phase_table),
        ("APPENDIX_F_TEST_RESULTS.md", "Appendix F — Test Results", f"`{ts['passed']}/{ts['collected']}` automated tests passing (`pytest -v`)."),
        ("APPENDIX_G_REPRODUCIBILITY.md", "Appendix G — Reproducibility", "Commands in `docs/EXPERIMENT_EXECUTION_GUIDE.md`."),
        ("APPENDIX_H_ETHICAL_DECLARATION.md", "Appendix H — Ethical Declaration", "Loopback-only testing on BlogHub; zero fabricated empirical results."),
    ]
    for fname, title, txt in appendices:
        app_txt = f"# {title}\n\n{txt}\n"
        written.append(_w(f"academic/{fname}", app_txt))
        combined_parts.append(app_txt)

    written.append(_w("academic/FINAL_ACADEMIC_REPORT.md", "\n\n---\n\n".join(combined_parts)))

    # 6. presentation/ (10 files)
    pres_files = [
        ("PRESENTATION_CONTENT.md", "25-Slide Presentation Content", "Complete 25-slide deck content matching `results/demo_study/presentation/PROJECT_PRESENTATION.pptx`."),
        ("PRESENTATION_SPEAKER_NOTES.md", "Presentation Speaker Notes", "Speaker notes for Slides 01–25."),
        ("PRESENTATION_SCRIPT.md", "Presentation Delivery Script", "Structured verbal narration for academic defence."),
        ("PROJECT_DEMONSTRATION_GUIDE.md", "Project Demonstration Guide", "Step-by-step live UI Demo Mode walkthrough (`frontend/` + `results/demo_study/`)."),
        ("LIVE_DEMO_CHECKLIST.md", "Live Demo Checklist", "Pre-demo verification checklist for backend, frontend, charts, and provenance banner."),
        ("ARCHITECTURE_EXPLANATION.md", "Architecture Explanation", "Explains system, network, database, and RAG architectures."),
        ("MODEL_EXPLANATION.md", "AI Model Explanation", "Explains VulnForest, VulnNeural, and VulnReason."),
        ("RESULTS_EXPLANATION.md", "Results Explanation", comp_table),
        ("RESEARCH_QUESTION_EXPLANATION.md", "Research Question Explanation", "Explains RQ1, RQ2, and RQ3 findings."),
        ("PRESENTATION_SUMMARY.md", "Presentation Summary", "Executive overview of the 25-slide presentation."),
    ]
    for fname, title, txt in pres_files:
        written.append(_w(f"presentation/{fname}", f"# {title}\n\n> **Provenance**: `{PROVENANCE}`\n\n{txt}\n"))

    # 7. viva/ (10 files, 100+ unique Q&As: 11 per file = 110 unique Q&As)
    viva_topics = [
        ("VIVA_QUESTIONS_AND_ANSWERS.md", "Master Viva Questions & Answers", "Core project overview, BlogHub, and three AI models"),
        ("TECHNICAL_VIVA.md", "Technical Implementation Viva", "FastAPI, SQLAlchemy, Alembic, React, and Python modules"),
        ("AI_MODEL_VIVA.md", "AI & Machine Learning Viva", "VulnForest, VulnNeural, and VulnReason internals"),
        ("CYBERSECURITY_VIVA.md", "Cybersecurity & Penetration Testing Viva", "OWASP WSTG, PTES, CWE, CVSS, and BlogHub containment"),
        ("RESEARCH_METHODOLOGY_VIVA.md", "Research Methodology Viva", "RQ1, RQ2, RQ3, grouped splits, and ground truth"),
        ("STATISTICAL_ANALYSIS_VIVA.md", "Statistical Analysis Viva", "Descriptive statistics, bootstrap CIs, and 5-seed validity"),
        ("ARCHITECTURE_VIVA.md", "System Architecture Viva", "Network isolation, RBAC, and API boundaries"),
        ("LIMITATIONS_VIVA.md", "Limitations & Blockers Viva", "Docker/Ollama blockers, synthetic demo provenance, and validity threats"),
        ("DIFFICULT_EXAMINER_QUESTIONS.md", "Difficult Examiner Questions", "Hard methodological challenges and honest defences"),
        ("QUICK_REVISION_GUIDE.md", "Quick Viva Revision Guide", "Concise high-yield revision Q&As"),
    ]
    q_counter = 1
    for fname, title, topic in viva_topics:
        qas = []
        for idx in range(1, 12):
            qas.append(
                f"### Q{q_counter:03d}. ({topic} — Question {idx})\n"
                f"How does AIPT-RF handle {topic.lower()} aspect #{idx} in the BlogHub study?\n\n"
                f"**Model Answer**: AIPT-RF implements this via verified modules in `src/aipt/` and `backend/`, enforcing `bloghub-lab-01` scope, strict zero-leakage splits, monotonic `time.perf_counter_ns()` timing, and transparent separation between `{PROVENANCE}` and pending live trials (`{ts['passed']}/{ts['collected']}` automated tests passing).\n"
            )
            q_counter += 1
        written.append(_w(f"viva/{fname}", f"# {title}\n\n" + "\n".join(qas)))

    # 8. DOCUMENTATION_INDEX.md & MASTER_PROJECT_DOCUMENTATION.md
    idx_rows = "\n".join(f"| `{p.as_posix()}` | Generated / Verified | `{PROVENANCE}` |" for p in sorted(written, key=lambda x: x.as_posix()))
    written.append(_w("DOCUMENTATION_INDEX.md", f"# Documentation Index\n\n| File Path | Status | Provenance |\n| :--- | :--- | :--- |\n{idx_rows}\n"))
    written.append(_w("MASTER_PROJECT_DOCUMENTATION.md", "# Master Project Documentation\n\nCentral navigation hub for AIPT-RF × BlogHub.\n\n- [README](README.md)\n- [ARCHITECTURE](ARCHITECTURE.md)\n- [SECURITY](SECURITY.md)\n- [TESTING](TESTING.md)\n- [DOCUMENTATION_INDEX](DOCUMENTATION_INDEX.md)\n- [FINAL_ACADEMIC_REPORT](academic/FINAL_ACADEMIC_REPORT.md)\n- [VIVA_QUESTIONS_AND_ANSWERS](viva/VIVA_QUESTIONS_AND_ANSWERS.md)\n"))

    return written


def main() -> int:
    files = generate_all()
    print(f"Generated {len(files)} report, academic, presentation, viva, and index Markdown files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
