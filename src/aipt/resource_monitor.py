"""CPU, peak memory, and optional GPU resource usage monitor."""

from __future__ import annotations

import os
import time
import tracemalloc
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator

import torch


@dataclass
class ResourceSnapshot:
    wall_seconds: float
    cpu_time_seconds: float
    cpu_utilization_pct: float
    peak_traced_memory_mb: float
    peak_gpu_memory_mb: float | None


@contextmanager
def monitor_resources() -> Iterator[list[ResourceSnapshot]]:
    """Measure CPU time, wall time, traced peak memory, and CUDA memory if available."""
    out: list[ResourceSnapshot] = []
    tracemalloc.start()
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    t0_wall = time.perf_counter()
    t0_cpu = time.process_time()
    try:
        yield out
    finally:
        t1_wall = time.perf_counter()
        t1_cpu = time.process_time()
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        wall_s = max(1e-9, t1_wall - t0_wall)
        cpu_s = max(0.0, t1_cpu - t0_cpu)
        cpu_count = os.cpu_count() or 1
        cpu_pct = min(100.0 * cpu_count, (cpu_s / wall_s) * 100.0)
        gpu_mb = (
            round(torch.cuda.max_memory_allocated() / (1024 * 1024), 4)
            if torch.cuda.is_available()
            else None
        )
        out.append(
            ResourceSnapshot(
                wall_seconds=round(wall_s, 6),
                cpu_time_seconds=round(cpu_s, 6),
                cpu_utilization_pct=round(cpu_pct, 2),
                peak_traced_memory_mb=round(peak_bytes / (1024 * 1024), 4),
                peak_gpu_memory_mb=gpu_mb,
            )
        )
