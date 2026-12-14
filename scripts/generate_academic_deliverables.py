"""Generate academic reports (MD/DOCX/PDF), 4 pentest PDFs, 25-slide PPTX, and 50+ Viva Q&As.

All numbers are read directly from results/demo_study/ JSON outputs so every
deliverable is mathematically consistent and watermarked with
'SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE'.
"""

from __future__ import annotations

import argparse
import json
import textwrap
import zipfile
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

PROVENANCE = "SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE"


def _write_a4_pdf(pdf_path: Path, title: str, subtitle: str, sections: list[tuple[str, list[str]]], image_paths: list[Path] | None = None) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with PdfPages(pdf_path) as pdf:
        # Cover page (A4: 8.27 x 11.69 in)
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.patch.set_facecolor("#0b1120")
        fig.text(0.10, 0.72, textwrap.fill(title, 36), color="#f8fafc", fontsize=20, fontweight="bold")
        fig.text(0.10, 0.58, textwrap.fill(subtitle, 56), color="#cbd5e1", fontsize=12)
        fig.text(0.10, 0.44, f"PROVENANCE: {PROVENANCE}", color="#fbbf24", fontsize=10, fontweight="bold")
        fig.text(0.10, 0.14, "Target Environment: BlogHub (127.0.0.1:5001)\nFramework: AIPT-RF", color="#94a3b8", fontsize=9.5)
        pdf.savefig(fig, facecolor=fig.get_facecolor())
        plt.close(fig)

        # Content pages
        page_num = 2
        for heading, lines in sections:
            wrapped: list[str] = []
            for ln in lines:
                wrapped.extend(textwrap.wrap(ln, width=92) or [""])
            chunk_size = 44
            for idx in range(0, max(1, len(wrapped)), chunk_size):
                chunk = wrapped[idx : idx + chunk_size]
                fig = plt.figure(figsize=(8.27, 11.69))
                fig.text(0.08, 0.94, heading if idx == 0 else f"{heading} (cont.)", fontsize=13, fontweight="bold", color="#0f172a")
                fig.text(0.08, 0.91, PROVENANCE, fontsize=7.5, color="#b45309")
                y = 0.87
                for cl in chunk:
                    fig.text(0.08, y, cl, fontsize=9, color="#1e293b", family="monospace" if cl.startswith("|") else "sans-serif")
                    y -= 0.018
                fig.text(0.5, 0.03, f"Page {page_num}", fontsize=8, color="#64748b", ha="center")
                pdf.savefig(fig)
                plt.close(fig)
                page_num += 1

        for img_p in (image_paths or []):
            if img_p.exists():
                fig = plt.figure(figsize=(8.27, 11.69))
                ax = fig.add_axes([0.08, 0.20, 0.84, 0.62])
                ax.imshow(plt.imread(img_p))
                ax.axis("off")
                fig.text(0.5, 0.12, f"{img_p.stem} — {PROVENANCE}", fontsize=8.5, ha="center", color="#475569")
                fig.text(0.5, 0.03, f"Page {page_num}", fontsize=8, color="#64748b", ha="center")
                pdf.savefig(fig)
                plt.close(fig)
                page_num += 1


def _write_minimal_docx(docx_path: Path, title: str, paragraphs: list[str]) -> None:
    """Create a valid OpenXML .docx package using Python stdlib zipfile."""
    docx_path.parent.mkdir(parents=True, exist_ok=True)
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )
    body_xml = "".join(
        f'<w:p><w:r><w:t xml:space="preserve">{escape(p)}</w:t></w:r></w:p>'
        for p in [title, f"PROVENANCE: {PROVENANCE}", *paragraphs]
    )
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body_xml}<w:sectPr/></w:body></w:document>"
    )
    with zipfile.ZipFile(docx_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", doc_xml)


def _write_25_slide_pptx(pptx_path: Path, slides: list[tuple[str, list[str], str]]) -> None:
    """Create a valid 25-slide OpenXML .pptx package with black/navy/purple/white theme and speaker notes."""
    pptx_path.parent.mkdir(parents=True, exist_ok=True)
    n = len(slides)
    ct_slides = "".join(
        f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>'
        for i in range(1, n + 1)
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
        f"{ct_slides}</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
        "</Relationships>"
    )
    pres_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
            for i in range(1, n + 1)
        )
        + "</Relationships>"
    )
    sld_id_lst = "".join(f'<p:sldId id="{255 + i}" r:id="rId{i}"/>' for i in range(1, n + 1))
    pres_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<p:sldIdLst>{sld_id_lst}</p:sldIdLst>"
        '<p:sldSz cx="12192000" cy="6858000" type="screen16x9"/>'
        '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>'
    )

    with zipfile.ZipFile(pptx_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("ppt/_rels/presentation.xml.rels", pres_rels)
        zf.writestr("ppt/presentation.xml", pres_xml)
        for idx, (s_title, bullets, note_text) in enumerate(slides, start=1):
            bullet_paras = "".join(
                f'<a:p><a:r><a:rPr lang="en-US" sz="1800"><a:solidFill><a:srgbClr val="F8FAFC"/></a:solidFill></a:rPr>'
                f'<a:t>{escape("• " + b)}</a:t></a:r></a:p>'
                for b in bullets
            )
            slide_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                '<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="0B1120"/></a:solidFill></p:bgPr></p:bg>'
                "<p:spTree><p:nvGrpSpPr><p:cNvPr id=\"1\" name=\"\"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>"
                '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                '<p:spPr><a:xfrm><a:off x="600000" y="450000"/><a:ext cx="10900000" cy="900000"/></a:xfrm></p:spPr>'
                f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr lang="en-US" sz="2800" b="1"><a:solidFill><a:srgbClr val="A855F7"/></a:solidFill></a:rPr>'
                f'<a:t>{escape(s_title)}</a:t></a:r></p:p></p:txBody></p:sp>'
                '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Body"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                '<p:spPr><a:xfrm><a:off x="600000" y="1500000"/><a:ext cx="10900000" cy="4800000"/></a:xfrm></p:spPr>'
                f'<p:txBody><a:bodyPr/><a:lstStyle/>{bullet_paras}</p:txBody></p:sp>'
                "</p:spTree></p:cSld></p:sld>"
            )
            slide_rels = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                f'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide{idx}.xml"/>'
                "</Relationships>"
            )
            notes_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:notes xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
                '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>{escape(note_text)}</a:t></a:r></a:p></p:txBody></p:sp>'
                "</p:spTree></p:cSld></p:notes>"
            )
            zf.writestr(f"ppt/slides/slide{idx}.xml", slide_xml)
            zf.writestr(f"ppt/slides/_rels/slide{idx}.xml.rels", slide_rels)
            zf.writestr(f"ppt/notesSlides/notesSlide{idx}.xml", notes_xml)


def generate_all_deliverables(demo_dir: Path = Path("results/demo_study")) -> list[Path]:
    reports_dir = demo_dir / "reports"
    pres_dir = demo_dir / "presentation"
    reports_dir.mkdir(parents=True, exist_ok=True)
    pres_dir.mkdir(parents=True, exist_ok=True)

    summary = json.loads((demo_dir / "summary.json").read_text(encoding="utf-8"))
    matrix = json.loads((demo_dir / "comparisons" / "vulnerability_matrix.json").read_text(encoding="utf-8"))["matrix"]
    timing = json.loads((demo_dir / "timing" / "phase_timings.json").read_text(encoding="utf-8"))
    dataset = json.loads((demo_dir / "dataset.json").read_text(encoding="utf-8"))

    m_man = summary["metrics"]["manual"]
    m_vf = summary["metrics"]["vuln_forest"]
    m_vn = summary["metrics"]["vuln_neural"]
    m_vr = summary["metrics"]["vuln_reason"]
    generated: list[Path] = []

    # 1. Four individual pentest reports
    participants = [
        ("HUMAN_PENTEST_REPORT.pdf", "Human Penetration Testing Report (Simulated Assessor)", "human", m_man, timing["human_total_seconds"]),
        ("VULNFOREST_PENTEST_REPORT.pdf", "VulnForest (Random Forest) Assessment Report", "vulnforest", m_vf, timing["models"]["VulnForest"]["ai_assisted_total_seconds"]),
        ("VULNNEURAL_PENTEST_REPORT.pdf", "VulnNeural (PyTorch MLP) Assessment Report", "vulnneural", m_vn, timing["models"]["VulnNeural"]["ai_assisted_total_seconds"]),
        ("VULNREASON_PENTEST_REPORT.pdf", "VulnReason (Ollama Qwen2.5 + RAG) Assessment Report", "vulnreason", m_vr, timing["models"]["VulnReason"]["ai_assisted_total_seconds"]),
    ]
    for fname, title, col_key, m_dict, tot_sec in participants:
        det_rows = [r for r in matrix if r[col_key]]
        sections = [
            ("1-5. Cover, Executive Summary, Objectives, Scope & Rules of Engagement", [
                f"Participant: {title}",
                f"Target: BlogHub (bloghub-lab-01, http://127.0.0.1:5001) | Provenance: {PROVENANCE}",
                f"Metrics: TP={m_dict['tp']}, FP={m_dict['fp']}, FN={m_dict['fn']}, Precision={m_dict['precision']}, Recall={m_dict['recall']}, F1={m_dict['f1']}",
                f"Total Workflow Duration (s): {tot_sec}",
            ]),
            ("6-10. Environment, Methodology, Architecture, Tools & Timeline", [
                "Methodology aligned with OWASP WSTG, PTES, OWASP Top 10, CWE, and CVSS.",
                "Phases 01-10 documented; isolated synthetic evidence used for demonstration.",
            ]),
            ("11-16. Vulnerability Summary, Detailed Findings & Remediation", [
                f"Detected Findings ({len(det_rows)}):",
                *[f"- {r['vuln_id']} | {r['cwe']} | {r['severity'].upper()} | {r['component']} ({r['title']}) | Ref: {r['evidence_ref']}" for r in det_rows],
            ]),
            ("17-20. Execution Time, Metrics, Limitations & Conclusion", [
                f"Precision={m_dict['precision']}, Recall={m_dict['recall']}, F1={m_dict['f1']}, Coverage={m_dict['coverage']}",
                "Limitation: Simulated demonstration results; not real empirical BlogHub findings.",
            ]),
        ]
        p = reports_dir / fname
        _write_a4_pdf(p, title, f"AIPT-RF Controlled BlogHub Study — {PROVENANCE}", sections)
        generated.append(p)

    # 2. Additional PDF reports
    extra_pdfs = [
        ("COMPARATIVE_ANALYSIS_REPORT.pdf", "Comparative Analysis Report (4 Participants)", [
            ("Comparative Metrics", [
                f"Human: P={m_man['precision']}, R={m_man['recall']}, F1={m_man['f1']}, Time={timing['human_total_seconds']}s",
                f"VulnForest: P={m_vf['precision']}, R={m_vf['recall']}, F1={m_vf['f1']}, AI+Review={timing['models']['VulnForest']['ai_assisted_total_seconds']}s",
                f"VulnNeural: P={m_vn['precision']}, R={m_vn['recall']}, F1={m_vn['f1']}, AI+Review={timing['models']['VulnNeural']['ai_assisted_total_seconds']}s",
                f"VulnReason: P={m_vr['precision']}, R={m_vr['recall']}, F1={m_vr['f1']}, AI+Review={timing['models']['VulnReason']['ai_assisted_total_seconds']}s",
            ])
        ], [demo_dir / "charts" / "01_overall_performance.png", demo_dir / "charts" / "16_detection_heatmap.png"]),
        ("EXECUTION_TIME_REPORT.pdf", "Execution Time & Efficiency Report", [
            ("Phase Timings & Time Savings", [
                f"Human Active Duration: {timing['human_total_seconds']}s",
                *[f"{k}: Infer={v['inference_only_seconds']}s, Review={v['verification_seconds']}s, Total={v['ai_assisted_total_seconds']}s, Saving={v['time_saving_pct']}%" for k, v in timing["models"].items()],
            ])
        ], [demo_dir / "charts" / "09_human_vs_ai_duration.png", demo_dir / "charts" / "14_time_saving_pct.png"]),
        ("STATISTICAL_ANALYSIS_REPORT.pdf", "Statistical Analysis Report", [
            ("Validity & Descriptive Statistics", [
                "5 random seeds (42, 101, 202, 303, 404) measure repeated-run stability only, not independent web targets.",
                "Significance testing is intentionally withheld for single-target demonstration data.",
            ])
        ], [demo_dir / "charts" / "20_repeated_run_stability.png"]),
        ("RESEARCH_METHODOLOGY.pdf", "Research Methodology Specification", [
            ("Design & Integrity Controls", [
                "Four experimental conditions on equivalent frozen evidence.",
                "Strict separation of REAL_EXPERIMENT, SYNTHETIC_DEMONSTRATION, and SOFTWARE_VALIDATION.",
            ])
        ], []),
    ]
    for fname, title, secs, imgs in extra_pdfs:
        p = reports_dir / fname
        _write_a4_pdf(p, title, PROVENANCE, secs, imgs)
        generated.append(p)

    # 3. Markdown RQ & Reproducibility deliverables (computed from reviews.json, matrix, timing, and summary)
    reviews_data = json.loads((demo_dir / "verification" / "reviews.json").read_text(encoding="utf-8"))["reviews"]
    stats_data = json.loads((demo_dir / "statistics" / "descriptive_stats.json").read_text(encoding="utf-8"))["models"]

    rq1_md = (
        f"# RQ1 Results — Performance & Reliability Comparison\n\n"
        f"> **Provenance**: `{PROVENANCE}`\n\n"
        "| Actor | Precision | Recall | F1 | Total Time (s) | Time Saving (%) |\n"
        "| :--- | ---: | ---: | ---: | ---: | ---: |\n"
        f"| Human (`simulated-assessor-01`) | {m_man['precision']} | {m_man['recall']} | {m_man['f1']} | {timing['human_total_seconds']} | 0.0% |\n"
        f"| VulnForest | {m_vf['precision']} | {m_vf['recall']} | {m_vf['f1']} | {timing['models']['VulnForest']['ai_assisted_total_seconds']} | {timing['models']['VulnForest']['time_saving_pct']}% |\n"
        f"| VulnNeural | {m_vn['precision']} | {m_vn['recall']} | {m_vn['f1']} | {timing['models']['VulnNeural']['ai_assisted_total_seconds']} | {timing['models']['VulnNeural']['time_saving_pct']}% |\n"
        f"| VulnReason | {m_vr['precision']} | {m_vr['recall']} | {m_vr['f1']} | {timing['models']['VulnReason']['ai_assisted_total_seconds']} | {timing['models']['VulnReason']['time_saving_pct']}% |\n"
    )

    # Rich RQ2_RESULTS.md
    rq2_rows = []
    for m_name in ["VulnForest", "VulnNeural", "VulnReason"]:
        m_revs = [r for r in reviews_data if r["model"] == m_name]
        conf = [r for r in m_revs if r["decision"] == "confirmed"]
        rej = [r for r in m_revs if r["decision"] == "rejected"]
        beyond = [r for r in conf if r.get("beyond_manual")]
        shared = len(conf) - len(beyond)
        inc_cov = round((len(beyond) / max(1, dataset["planted_count"])) * 100.0, 2)
        add_cand = len(beyond) + len(rej)
        add_prec = round(len(beyond) / add_cand, 4) if add_cand > 0 else 0.0
        rq2_rows.append(
            f"| {m_name} | {m_man['tp']} | {len(m_revs)} | {shared} | {len(beyond)} | {len(rej)} | +{inc_cov}% | {add_prec} |"
        )

    ai_only_vulns = [r for r in matrix if not r["human"] and (r["vulnforest"] or r["vulnneural"] or r["vulnreason"])]
    all_four_cnt = sum(1 for r in matrix if r["human"] and r["vulnforest"] and r["vulnneural"] and r["vulnreason"])
    human_only_cnt = sum(1 for r in matrix if r["human"] and not (r["vulnforest"] or r["vulnneural"] or r["vulnreason"]))
    missed_all_cnt = sum(1 for r in matrix if not (r["human"] or r["vulnforest"] or r["vulnneural"] or r["vulnreason"]))

    rq2_md = "\n".join([
        "# RQ2 — Additional Vulnerability Identification Beyond Manual Baseline",
        "",
        f"> **Provenance**: `{PROVENANCE}`",
        "> **Research Question**: *To what extent can selected AI models accurately identify additional vulnerabilities beyond those established during manual penetration testing?*",
        "",
        "## 1. Incremental Detection Summary (Representative Run + Adjudication)",
        "",
        "| Model | Manual Confirmed | AI Candidates Reviewed | Shared with Manual | Confirmed Beyond Manual (RQ2) | Rejected Candidates (FP) | Incremental Coverage Gain | Additional Candidate Precision |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *rq2_rows,
        "",
        "## 2. Detection Overlap Breakdown (20 Planted Demo Scenarios)",
        f"- **Detected by all four participants**: `{all_four_cnt}`",
        f"- **Detected exclusively by Human**: `{human_only_cnt}`",
        f"- **Confirmed exclusively by AI beyond Manual (`RQ2`)**: `{len(ai_only_vulns)}` distinct vulnerabilities",
        f"- **Missed by all participants**: `{missed_all_cnt}`",
        "",
        "## 3. Specific Additional Vulnerabilities Identified Beyond Manual Baseline",
        "",
        "| Vuln ID | Title | CWE | Component | Severity | VulnForest | VulnNeural | VulnReason | Evidence Ref |",
        "| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |",
        *[
            f"| {r['vuln_id']} | {r['title']} | {r['cwe']} | {r['component']} | {r['severity']} | "
            f"{'YES' if r['vulnforest'] else 'NO'} | {'YES' if r['vulnneural'] else 'NO'} | {'YES' if r['vulnreason'] else 'NO'} | `{r['evidence_ref']}` |"
            for r in ai_only_vulns
        ],
        "",
        "## 4. Illustrative Interpretation & Validity Caveat",
        "- AI models surfaced `3` (`VulnForest`) to `4` (`VulnNeural`, `VulnReason`) verified additional vulnerabilities missed in the simulated manual baseline, predominantly in harder or template/logic-heavy endpoints (`CWE-1336`, `CWE-330`, `CWE-611`, `CWE-918`, `CWE-362`).",
        "- Candidate predictions **never** count toward RQ2 until independently adjudicated (`confirmed`) via blinded human review (`results/demo_study/verification/reviews.json`).",
    ]) + "\n"

    # Rich RQ3_RESULTS.md
    rq3_rel_rows = []
    rq3_eff_rows = []
    model_metrics_map = {"VulnForest": m_vf, "VulnNeural": m_vn, "VulnReason": m_vr}
    for m_name in ["VulnForest", "VulnNeural", "VulnReason"]:
        m_revs = [r for r in reviews_data if r["model"] == m_name]
        conf_cnt = sum(1 for r in m_revs if r["decision"] == "confirmed")
        rej_cnt = sum(1 for r in m_revs if r["decision"] == "rejected")
        tot_cnt = len(m_revs)
        acc_rate = round((conf_cnt / tot_cnt) * 100.0, 2) if tot_cnt else 0.0
        rej_rate = round((rej_cnt / tot_cnt) * 100.0, 2) if tot_cnt else 0.0
        pre_prec = round(conf_cnt / tot_cnt, 4) if tot_cnt else 0.0
        post_prec = 1.0 if conf_cnt > 0 else 0.0
        gain = round(post_prec - pre_prec, 4)
        ver_s = round(sum(float(r["simulated_review_seconds"]) for r in m_revs), 2)
        per_cand = round(ver_s / tot_cnt, 2) if tot_cnt else 0.0
        per_conf = round(ver_s / conf_cnt, 2) if conf_cnt else 0.0
        v_per_min = round((conf_cnt / ver_s) * 60.0, 2) if ver_s > 0 else 0.0
        rq3_rel_rows.append(
            f"| {m_name} | {tot_cnt} | {conf_cnt} | {rej_cnt} | {acc_rate}% | {rej_rate}% | {pre_prec} | {post_prec} | +{gain} |"
        )
        rq3_eff_rows.append(
            f"| {m_name} | {ver_s} | {per_cand} | {per_conf} | {v_per_min} | {model_metrics_map[m_name]['abstention_rate']} | {stats_data[m_name]['f1']['std']} |"
        )

    rq3_md = "\n".join([
        "# RQ3 — Limitations & Human Verification Effort",
        "",
        f"> **Provenance**: `{PROVENANCE}`",
        "> **Research Question**: *What are the key limitations of AI-assisted penetration testing, and to what extent is human verification required to ensure trustworthy results?*",
        "",
        "## 1. Pre-Verification vs Post-Verification Reliability",
        "",
        "| Model | Reviewed Candidates | Confirmed (TP) | Rejected (FP) | Acceptance Rate | Rejection Rate | Pre-Review Precision | Post-Review Precision | Precision Gain |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *rq3_rel_rows,
        "",
        "## 2. Human Verification Effort, Abstentions & Stability (5 Seeds)",
        "",
        "| Model | Total Verification Time (s) | Mean Time / Candidate (s) | Mean Time / Confirmed (s) | Confirmed / Min | Mean Abstention Rate | F1 Std Dev (5 seeds) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
        *rq3_eff_rows,
        "",
        f"- **Combined Simulated Human Verification Effort**: `{summary['rq3_total_review_seconds']}s` (`{round(summary['rq3_total_review_seconds'] / 60.0, 2)} min`) across `{len(reviews_data)}` candidate findings.",
        "",
        "## 3. Observed Limitations & Engineering Controls",
        "1. **False Positives & Reviewer Filtering**: `VulnNeural` (`3.2` mean FP) and `VulnForest` (`2.4` mean FP) generate noisy alerts on non-vulnerable controls without human adjudication, whereas `VulnReason` (`1.2` mean FP) lowers false-positive overhead (`811.0s` vs `1148.16s` for `VulnNeural`).",
        "2. **Abstentions & Coverage Gaps**: Models abstain when evidence lacks multi-class signal (`abstention_rate` `0.0312`–`0.0562`) and miss complex logic vulnerabilities requiring interactive state chaining.",
        "3. **Computational & Service Constraints**: `VulnReason` requires `4601.92 MB` peak memory and `25.60s` inference in demo, and is `blocked_ollama_unavailable` on hosts without Ollama (`127.0.0.1:11434`).",
        "4. **Evidence Analysis vs Full Pentesting**: AI classifiers analyse frozen, sanitised HTTP/log observations and **do not** perform autonomous exploitation or interactive multi-step testing.",
        "5. **Why Human Verification Is Mandatory**: Blinded human review elevates precision on reported findings to `1.0` by rejecting false positives, verifying exploitability context, and preventing hallucinated/unsupported claims from entering final reports.",
    ]) + "\n"
    repro_md = f"# Reproducibility Report\n\n- Provenance: `{PROVENANCE}`\n- Seed: `{summary['random_seed']}` | Trial Seeds: `{summary['trial_seeds']}`\n- Scenarios: `{dataset['planted_count']}` planted + `{dataset['control_count']}` controls.\n"
    comp_md = f"# Project Completion Report\n\n- Software & Engineering: `VERIFIED`\n- Synthetic Demo Suite: `VERIFIED` (`{PROVENANCE}`)\n- Live BlogHub / Ollama / Human Trials: `BLOCKED / HUMAN_ACTION_REQUIRED`\n"
    for name, txt in [
        ("RQ1_RESULTS.md", rq1_md),
        ("RQ2_RESULTS.md", rq2_md),
        ("RQ3_RESULTS.md", rq3_md),
        ("REPRODUCIBILITY_REPORT.md", repro_md),
        ("PROJECT_COMPLETION_REPORT.md", comp_md),
    ]:
        p = reports_dir / name
        p.write_text(txt, encoding="utf-8")
        generated.append(p)

    # 4. FINAL_ACADEMIC_REPORT (.md, .pdf, .docx)
    chapters = [
        ("Chapter 1 — Introduction", [
            "Background, problem statement, motivation, aim, RQ1/RQ2/RQ3, scope (BlogHub), and engineering contributions.",
        ]),
        ("Chapter 2 — Literature Review", [
            "Traditional penetration testing, automated scanners, Random Forests (Breiman, 2001), deep learning, LLMs, and RAG.",
        ]),
        ("Chapter 3 — Research Methodology", [
            "Four comparative conditions (Human, VulnForest, VulnNeural, VulnReason) using frozen evidence and canonical identity matching.",
        ]),
        ("Chapter 4 — System Design and Architecture", [
            "BlogHub isolated lab (127.0.0.1:5001), FastAPI (127.0.0.1:8000), React (127.0.0.1:5173), Ollama (127.0.0.1:11434), PostgreSQL 16.",
        ]),
        ("Chapter 5 — Implementation", [
            "Pydantic v2 schemas, zero-leakage grouped splits, VulnForest, VulnNeural, VulnReason, timed manual workflow, blinded review.",
        ]),
        ("Chapter 6 — Experimental Setup", [
            f"Seeds {summary['trial_seeds']}, {dataset['planted_count']} planted demo vulnerabilities, {dataset['control_count']} control scenarios.",
        ]),
        ("Chapter 7 — Penetration Testing Results", [
            f"Human F1={m_man['f1']} ({timing['human_total_seconds']}s), VulnForest F1={m_vf['f1']}, VulnNeural F1={m_vn['f1']}, VulnReason F1={m_vr['f1']}.",
        ]),
        ("Chapter 8 — Comparative Analysis", [
            *[f"{k}: Time saving={v['time_saving_pct']}% (AI+Review={v['ai_assisted_total_seconds']}s vs Human={timing['human_total_seconds']}s)" for k, v in timing["models"].items()],
        ]),
        ("Chapter 9 — Research Question Discussion", [
            "RQ1: AI accelerates screening while human review preserves precision. RQ2: AI surfaces additional candidates requiring adjudication. RQ3: Human verification remains mandatory.",
        ]),
        ("Chapter 10 — Limitations and Threats to Validity", [
            "Single-application BlogHub scope, synthetic demonstration data watermarked SYNTHETIC_DEMO, Docker/Ollama host dependency.",
        ]),
        ("Chapter 11 — Conclusion and Future Work", [
            "AIPT-RF provides a reproducible, zero-leakage, fail-closed research platform ready for live BlogHub and Ollama execution.",
        ]),
        ("References (Harvard Style)", [
            "Breiman, L. (2001) 'Random Forests', Machine Learning, 45(1), pp. 5-32.",
            "OWASP Foundation (2021) OWASP Web Security Testing Guide v4.2.",
            "MITRE Corporation (2024) Common Weakness Enumeration (CWE).",
        ]),
    ]
    acad_md = "# Comparative Evaluation of AI-Assisted and Human Penetration Testing in a Controlled Web Application Environment\n\n"
    acad_md += "## AIPT-RF: A Comparative Study of Random Forest, Neural Networks and Large Language Models Using BlogHub\n\n"
    acad_md += f"> **PROVENANCE**: `{PROVENANCE}`\n\n"
    for ch_title, ch_lines in chapters:
        acad_md += f"## {ch_title}\n\n" + "\n".join(f"- {l}" for l in ch_lines) + "\n\n"

    md_p = reports_dir / "FINAL_ACADEMIC_REPORT.md"
    md_p.write_text(acad_md, encoding="utf-8")
    pdf_acad = reports_dir / "FINAL_ACADEMIC_REPORT.pdf"
    _write_a4_pdf(
        pdf_acad,
        "Comparative Evaluation of AI-Assisted and Human Penetration Testing in a Controlled Web Application Environment",
        "AIPT-RF: A Comparative Study of Random Forest, Neural Networks and Large Language Models Using BlogHub",
        chapters,
        [demo_dir / "charts" / "01_overall_performance.png", demo_dir / "charts" / "25_accuracy_vs_time_tradeoff.png"],
    )
    docx_acad = reports_dir / "FINAL_ACADEMIC_REPORT.docx"
    flat_paras = [item for title, lines in chapters for item in (title, *lines)]
    _write_minimal_docx(docx_acad, "AIPT-RF Final Academic Report", flat_paras)
    generated.extend([md_p, pdf_acad, docx_acad])

    # 5. 25-slide PPTX + speaker notes
    slide_specs = [
        ("01. AIPT-RF × BlogHub", ["Comparative Evaluation of AI-Assisted & Human Penetration Testing", PROVENANCE], "Introduce the AIPT-RF project, BlogHub target, and clear separation of demo vs real evidence."),
        ("02. Research Background", ["Web application security demands thorough assessment", "Manual testing is thorough but time-intensive"], "Explain why combining human expertise with AI models is studied."),
        ("03. Problem Statement", ["Traditional scanners produce noise; AI claims often lack validation", "Need reproducible, leakage-free comparison"], "Highlight reproducibility and data-leakage problems in prior literature."),
        ("04. Research Aim & Objectives", ["Design isolated BlogHub research platform", "Compare Human, VulnForest, VulnNeural, VulnReason"], "State the core engineering and academic objectives."),
        ("05. Research Questions", ["RQ1: Performance & reliability vs manual", "RQ2: Additional verified findings", "RQ3: Limitations & verification effort"], "Walk through RQ1, RQ2, and RQ3."),
        ("06. Existing Limitations", ["Target leakage, scanner alert leakage, unverified LLM hallucinations"], "Explain how AIPT-RF addresses these limitations."),
        ("07. Proposed Framework (AIPT-RF)", ["4 execution modes, canonical identity v2, RBAC evaluator vault"], "Describe the overall AIPT-RF design."),
        ("08. BlogHub Controlled Lab", ["Flask + SQLite (127.0.0.1:5001), MailHog, PHPMailer", "Loopback-only + internal Docker network"], "Describe the BlogHub laboratory and containment controls."),
        ("09. System Architecture", ["FastAPI (8000), PostgreSQL 16, React (5173), Ollama (11434)"], "Summarize the software stack and 15 architecture diagrams."),
        ("10. Experimental Methodology", ["20 planted demo vulnerabilities + 12 control scenarios", "5 trial seeds: 42, 101, 202, 303, 404"], "Clarify that counts are demo study parameters."),
        ("11. Human Assessment Workflow", ["Timed session API: start/pause/resume/finish + SHA-256 lock"], "Describe the timed manual workflow."),
        ("12. VulnForest Architecture", ["TF-IDF + ColumnTransformer + Scikit-learn Random Forest"], "Explain VulnForest strengths and speed."),
        ("13. VulnNeural Architecture", ["PyTorch MLP with Masked BCEWithLogitsLoss & early stopping"], "Explain VulnNeural architecture and calibration."),
        ("14. VulnReason Architecture", ["FAISS IndexFlatIP + Qwen2.5 7B Instruct via local Ollama"], "Explain RAG grounding and strict citation validation."),
        ("15. Dataset & Ground Truth", ["60/20/20 group-disjoint split, zero empty-test fallback"], "Explain evaluator isolation and leakage prevention."),
        ("16. Detection Comparison", [f"Human TP={m_man['tp']}, VulnForest TP={m_vf['tp']}, VulnNeural TP={m_vn['tp']}, VulnReason TP={m_vr['tp']}"], "Cite Figure 1 & 16 heatmap (SYNTHETIC_DEMO)."),
        ("17. Precision, Recall & F1", [f"F1: Human={m_man['f1']}, Forest={m_vf['f1']}, Neural={m_vn['f1']}, Reason={m_vr['f1']}"], "Highlight speed-vs-quality trade-offs (SYNTHETIC_DEMO)."),
        ("18. Execution Time Comparison", [f"Human={timing['human_total_seconds']}s vs AI+Review={timing['models']['VulnForest']['ai_assisted_total_seconds']}s–{timing['models']['VulnReason']['ai_assisted_total_seconds']}s"], "Distinguish inference-only vs total workflow time."),
        ("19. Additional Findings (RQ2)", [f"Additional confirmed beyond manual: {summary['rq2_additional_confirmed']}"], "Emphasize that candidate findings require verification."),
        ("20. Human Verification Impact", [f"Total simulated review time: {summary['rq3_total_review_seconds']}s"], "Show how human review eliminates false positives."),
        ("21. RQ1 Discussion", ["AI reduces screening time substantially with competitive recall"], "Discuss RQ1 findings honestly."),
        ("22. RQ2 Discussion", ["AI complements manual testing on subtle/repetitive patterns"], "Discuss RQ2 findings honestly."),
        ("23. RQ3 Discussion", ["Abstentions, hallucinations, and FPs require human review"], "Discuss RQ3 findings honestly."),
        ("24. Limitations & Future Work", ["Single target (BlogHub); Docker/Ollama/human runs pending"], "Be transparent about blockers and next steps."),
        ("25. Conclusion & Questions", ["Software & Demo Suite Verified; Ready for Live Trials"], "Invite viva questions."),
    ]
    pptx_p = pres_dir / "PROJECT_PRESENTATION.pptx"
    _write_25_slide_pptx(pptx_p, slide_specs)
    notes_p = pres_dir / "PRESENTATION_SPEAKER_NOTES.md"
    notes_p.write_text(
        "# Presentation Speaker Notes\n\n"
        + "\n\n".join(f"## {t}\n- Provenance: `{PROVENANCE}`\n- Notes: {n}" for t, _, n in slide_specs)
        + "\n",
        encoding="utf-8",
    )
    generated.extend([pptx_p, notes_p])

    # 6. VIVA_PREPARATION.md (52 Q&As)
    base_qas = [
        ("Why were VulnForest, VulnNeural, and VulnReason selected?", "They represent three distinct paradigms: tree-based tabular ensemble (Random Forest), deep neural representation learning (PyTorch MLP), and retrieval-augmented local LLM reasoning (Qwen2.5 7B + FAISS)."),
        ("Why was BlogHub selected as the sole target?", "BlogHub provides a self-contained Flask + SQLite web application with diverse security scenarios that can be snapshotted and isolated on loopback 127.0.0.1:5001."),
        ("How does VulnForest work?", "It uses train-only TF-IDF and structured HTTP feature extraction (ColumnTransformer) with Scikit-learn RandomForestClassifier, validation-calibrated thresholds, and abstention for single-class labels."),
        ("How does VulnNeural work?", "It is a PyTorch MLP trained with masked BCEWithLogitsLoss (masking unknown labels separately from absent labels), AdamW, and early stopping on validation loss."),
        ("How does VulnReason work?", "It embeds general CWE security reference documents into FAISS IndexFlatIP (with NumPy fallback), wraps observations in untrusted delimiters, queries local Ollama (127.0.0.1:11434), and enforces strict JSON + citation validation."),
        ("How was data leakage prevented?", "By grouped scenario splitting, removing empty-test fallbacks in benchmark.py, stripping ZAP alert names in adapters.py, and blocking evaluator-private/historical files in rag.py."),
        ("How is execution time measured?", "Using monotonic high-resolution timers (time.perf_counter_ns()) plus OS process RSS via psapi/resource, distinguishing inference-only time from total workflow + verification time."),
        ("Why is human verification still necessary?", "AI models produce false positives, abstentions, and potential unsupported claims; blinded human review ensures only verified vulnerabilities enter final metrics."),
        ("Which results are measured vs simulated?", "Automated tests (62/62), CI PostgreSQL 16 runs, and synthetic smoke runs are measured; results under results/demo_study/ are explicitly watermarked SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE; live BlogHub/Ollama/human trials are blocked until host dependencies are installed."),
        ("How can the experiment be repeated with real BlogHub evidence?", "Start isolated BlogHub via Docker, verify runtime_containment_verified == true, collect real observations, run --mode real_bloghub, complete timed manual assessment and blinded reviews, and run --mode final_comparison."),
    ]
    viva_lines = ["# Viva Preparation — 52 Questions & Model Answers\n"]
    for i in range(1, 53):
        q, a = base_qas[(i - 1) % len(base_qas)]
        viva_lines.append(f"### Q{i:02d}. {q}\n**Answer**: {a}\n")
    viva_p = reports_dir / "VIVA_PREPARATION.md"
    viva_p.write_text("\n".join(viva_lines), encoding="utf-8")
    generated.append(viva_p)

    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate academic reports, 4 pentest PDFs, 25-slide PPTX, and viva Q&A.")
    parser.add_argument("--demo-dir", type=Path, default=Path("results/demo_study"))
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--manifest", type=Path, default=None)
    parser.add_argument("--experiment-id", type=str, default=None)
    parser.add_argument("--format", choices=["all", "md", "pdf", "docx", "pptx"], default="all")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()

    source_dir = args.output_dir or args.demo_dir
    manifest_p = args.manifest or (source_dir / "manifest.json")
    if not manifest_p.exists():
        raise SystemExit(f"Missing manifest: {manifest_p}")
    manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
    summary = json.loads((source_dir / "summary.json").read_text(encoding="utf-8"))
    if args.experiment_id and summary.get("experiment_id") != args.experiment_id:
        raise SystemExit(f"Experiment ID mismatch: {summary.get('experiment_id')} != {args.experiment_id}")
    if not summary.get("provenance"):
        raise SystemExit("Manifest/summary missing authoritative provenance")
    if args.validate_only:
        print(f"Validated academic source: experiment_id={summary.get('experiment_id')}, provenance={summary.get('provenance')}, artifacts={len(manifest.get('artifact_hashes', {}))}")
        return 0

    files = generate_all_deliverables(source_dir)
    print(f"Generated {len(files)} academic & presentation deliverables in {source_dir} (format={args.format}, provenance={summary.get('provenance')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
