"""Validate all generated Markdown files, links, Mermaid blocks, word counts, and metrics."""

from __future__ import annotations

import json
import re
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#\s]+)")


def validate_all() -> dict[str, object]:
    roots = [
        Path("."),
        Path("docs"),
        Path("reports"),
        Path("academic"),
        Path("presentation"),
        Path("viva"),
    ]
    md_files: list[Path] = []
    for r in roots:
        if r == Path("."):
            md_files.extend(sorted(r.glob("*.md")))
        elif r.exists():
            md_files.extend(sorted(r.rglob("*.md")))

    empty_files: list[str] = []
    broken_links: list[str] = []
    unclosed_mermaid: list[str] = []
    total_words = 0
    mermaid_count = 0

    for p in md_files:
        text = p.read_text(encoding="utf-8")
        if not text.strip():
            empty_files.append(p.as_posix())
        total_words += len(text.split())
        opens = text.count("```mermaid")
        mermaid_count += opens
        if text.count("```") % 2 != 0:
            unclosed_mermaid.append(p.as_posix())
        for m in LINK_RE.finditer(text):
            target = m.group(1)
            if target.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            resolved = (p.parent / target).resolve()
            if not resolved.exists():
                broken_links.append(f"{p.as_posix()} -> {target}")

    summary = json.loads(Path("results/demo_study/summary.json").read_text(encoding="utf-8"))
    report_txt = Path("reports/comparison/COMPARATIVE_ANALYSIS_REPORT.md").read_text(encoding="utf-8")
    metrics_consistent = (
        str(summary["metrics"]["manual"]["f1"]) in report_txt
        and str(summary["metrics"]["vuln_reason"]["f1"]) in report_txt
    )

    result = {
        "markdown_files_checked": len(md_files),
        "empty_files": empty_files,
        "broken_links": broken_links,
        "unclosed_code_fences": unclosed_mermaid,
        "mermaid_diagrams": mermaid_count,
        "total_word_count": total_words,
        "metrics_consistent": metrics_consistent,
    }
    report_lines = [
        "# Documentation Validation Report",
        "",
        f"- **Markdown Files Checked**: `{len(md_files)}`",
        f"- **Total Word Count**: `{total_words}`",
        f"- **Mermaid Diagrams Embedded**: `{mermaid_count}`",
        f"- **Empty Files**: `{len(empty_files)}`",
        f"- **Broken Relative Links**: `{len(broken_links)}`",
        f"- **Unclosed Code/Mermaid Fences**: `{len(unclosed_mermaid)}`",
        f"- **Canonical Metrics Consistent**: `{metrics_consistent}`",
    ]
    if broken_links:
        report_lines.extend(["", "## Broken Links", *[f"- {b}" for b in broken_links]])
    Path("docs/DOCUMENTATION_VALIDATION_REPORT.md").write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    return result


def main() -> int:
    res = validate_all()
    print(json.dumps(res, indent=2))
    return 0 if (not res["empty_files"] and not res["broken_links"] and not res["unclosed_code_fences"] and res["metrics_consistent"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
