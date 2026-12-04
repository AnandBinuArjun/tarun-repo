"""Research tests for high-resolution timing and resource monitoring."""

from __future__ import annotations

import time

from aipt.resource_monitor import monitor_resources
from aipt.timing import ExperimentTimer, compute_timing_stats, format_hms


def test_timer_perf_counter_ns_and_hms() -> None:
    timer = ExperimentTimer()
    with timer.measure("inference"):
        time.sleep(0.02)
    rec = timer.records[0]
    assert rec.phase == "inference"
    assert rec.duration_seconds >= 0.015
    assert rec.duration_ms >= 15.0
    assert format_hms(3661.25) == "01:01:01.250"

    stats = compute_timing_stats([0.1, 0.2, 0.3], observations_count=10, verified_findings_count=2)
    assert stats["mean_s"] == 0.2
    assert stats["median_s"] == 0.2
    assert stats["p95_s"] == 0.3
    assert stats["observations_per_second"] == 50.0
    assert stats["verified_findings_per_minute"] == 600.0


def test_resource_monitor_records_cpu_and_memory() -> None:
    with monitor_resources() as res:
        _ = [i * i for i in range(10000)]
    assert len(res) == 1
    assert res[0].wall_seconds > 0
    assert res[0].peak_traced_memory_mb >= 0
