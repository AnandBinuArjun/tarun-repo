"""CPU, OS process resident memory (RSS), traced memory, and optional GPU monitor."""

from __future__ import annotations

import ctypes
import os
import sys
import time
import tracemalloc
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator

import torch


def _get_process_rss_mb() -> tuple[float, float]:
    """Return (current_rss_mb, peak_rss_mb) from the OS process."""
    if sys.platform == "win32":
        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        from ctypes import wintypes

        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        kernel32 = ctypes.windll.kernel32
        psapi = ctypes.windll.psapi
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
            wintypes.DWORD,
        ]
        psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
        try:
            handle = kernel32.GetCurrentProcess()
            if psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                return (
                    round(counters.WorkingSetSize / (1024 * 1024), 4),
                    round(counters.PeakWorkingSetSize / (1024 * 1024), 4),
                )
        except OSError:
            pass
        return (0.0, 0.0)

    import resource

    usage = resource.getrusage(resource.RUSAGE_SELF)
    # On Linux ru_maxrss is in KiB; on macOS in bytes
    divisor = 1024.0 if sys.platform.startswith("linux") else (1024.0 * 1024.0)
    peak_mb = round(usage.ru_maxrss / divisor, 4)
    return (peak_mb, peak_mb)


@dataclass
class ResourceSnapshot:
    wall_seconds: float
    cpu_time_seconds: float
    cpu_utilization_pct: float
    peak_traced_memory_mb: float
    process_rss_mb: float
    peak_process_rss_mb: float
    peak_gpu_memory_mb: float | None


@contextmanager
def monitor_resources() -> Iterator[list[ResourceSnapshot]]:
    """Measure CPU time, wall time, OS process RSS, traced memory, and CUDA memory."""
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
        rss_mb, peak_rss_mb = _get_process_rss_mb()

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
                process_rss_mb=rss_mb,
                peak_process_rss_mb=peak_rss_mb,
                peak_gpu_memory_mb=gpu_mb,
            )
        )
