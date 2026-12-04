"""Shared high-resolution timing module using time.perf_counter_ns() and UTC timestamps.

Separates lab startup/reset, evidence collection, preprocessing, training,
model loading, RAG indexing, inference, finding processing, human verification,
and report generation to prevent double-counting.
"""

from __future__ import annotations

import math
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterator

TIMING_PHASES = (
    "lab_startup",
    "lab_reset",
    "evidence_collection",
    "preprocessing",
    "training",
    "model_loading",
    "rag_indexing",
    "inference",
    "finding_processing",
    "human_verification",
    "report_generation",
    "end_to_end",
)


def format_hms(seconds: float) -> str:
    """Format seconds as HH:MM:SS.mmm."""
    total_ms = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(total_ms, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d}.{ms:03d}"


@dataclass
class PhaseTiming:
    phase: str
    start_utc: str
    end_utc: str
    duration_seconds: float
    duration_ms: float
    human_duration: str
    overlaps_with: list[str] = field(default_factory=list)


class ExperimentTimer:
    """Measures independent experiment phases via perf_counter_ns() and UTC timestamps."""

    def __init__(self) -> None:
        self.records: list[PhaseTiming] = []

    @contextmanager
    def measure(self, phase: str, *, overlaps_with: list[str] | None = None) -> Iterator[None]:
        start_dt = datetime.now(timezone.utc)
        t0 = time.perf_counter_ns()
        try:
            yield
        finally:
            t1 = time.perf_counter_ns()
            end_dt = datetime.now(timezone.utc)
            dur_s = (t1 - t0) / 1_000_000_000.0
            dur_ms = (t1 - t0) / 1_000_000.0
            self.records.append(
                PhaseTiming(
                    phase=phase,
                    start_utc=start_dt.isoformat(),
                    end_utc=end_dt.isoformat(),
                    duration_seconds=round(dur_s, 6),
                    duration_ms=round(dur_ms, 3),
                    human_duration=format_hms(dur_s),
                    overlaps_with=list(overlaps_with or []),
                )
            )

    def to_dict(self) -> dict[str, Any]:
        return {"phases": [r.__dict__ for r in self.records]}


def compute_timing_stats(
    durations_seconds: list[float],
    *,
    observations_count: int | None = None,
    verified_findings_count: int | None = None,
) -> dict[str, float | None]:
    """Compute descriptive timing statistics from actual measured durations."""
    if not durations_seconds:
        return {
            "mean_s": None,
            "median_s": None,
            "min_s": None,
            "max_s": None,
            "std_s": None,
            "p95_s": None,
            "observations_per_second": None,
            "verified_findings_per_minute": None,
        }
    vals = sorted(float(x) for x in durations_seconds)
    n = len(vals)
    mean_v = sum(vals) / n
    mid = n // 2
    med_v = vals[mid] if n % 2 == 1 else (vals[mid - 1] + vals[mid]) / 2.0
    var_v = sum((x - mean_v) ** 2 for x in vals) / (n - 1) if n > 1 else 0.0
    std_v = math.sqrt(var_v)
    p95_idx = min(n - 1, int(math.ceil(0.95 * n)) - 1)
    p95_v = vals[p95_idx]

    obs_rate = round(observations_count / mean_v, 6) if (observations_count is not None and mean_v > 0) else None
    find_rate = (
        round((verified_findings_count / mean_v) * 60.0, 6)
        if (verified_findings_count is not None and mean_v > 0)
        else None
    )
    return {
        "mean_s": round(mean_v, 6),
        "median_s": round(med_v, 6),
        "min_s": round(vals[0], 6),
        "max_s": round(vals[-1], 6),
        "std_s": round(std_v, 6),
        "p95_s": round(p95_v, 6),
        "observations_per_second": obs_rate,
        "verified_findings_per_minute": find_rate,
    }
