"""Statistical analysis for AIPT-RF: target-cluster bootstrap CIs, paired comparisons, and Holm correction.

Never treats repeated runs of one target as independent samples.
Refuses significance claims when independent group sample size is inadequate.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy import stats


@dataclass
class BootstrapCI:
    mean: float | None
    median: float | None
    ci_low: float | None
    ci_high: float | None
    n_groups: int
    confidence_level: float


def target_cluster_bootstrap_ci(
    group_values: list[float],
    *,
    n_resamples: int = 1000,
    confidence_level: float = 0.95,
    seed: int = 42,
) -> BootstrapCI:
    """Compute bootstrap confidence interval resampling by independent target/family groups."""
    n = len(group_values)
    if n == 0:
        return BootstrapCI(None, None, None, None, 0, confidence_level)
    arr = np.asarray(group_values, dtype=float)
    mean_val = float(np.mean(arr))
    med_val = float(np.median(arr))
    if n < 2:
        return BootstrapCI(round(mean_val, 6), round(med_val, 6), None, None, n, confidence_level)

    rng = np.random.default_rng(seed)
    boot_means = np.empty(n_resamples, dtype=float)
    for i in range(n_resamples):
        sample = rng.choice(arr, size=n, replace=True)
        boot_means[i] = float(np.mean(sample))

    alpha = 1.0 - confidence_level
    ci_low = float(np.quantile(boot_means, alpha / 2.0))
    ci_high = float(np.quantile(boot_means, 1.0 - alpha / 2.0))
    return BootstrapCI(
        mean=round(mean_val, 6),
        median=round(med_val, 6),
        ci_low=round(ci_low, 6),
        ci_high=round(ci_high, 6),
        n_groups=n,
        confidence_level=confidence_level,
    )


def holm_bonferroni(p_values: list[float]) -> list[float]:
    """Apply Holm-Bonferroni step-down correction to a list of p-values."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    prev_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        adj = min(1.0, p * (m - rank))
        adj = max(adj, prev_max)
        prev_max = adj
        adjusted[orig_idx] = round(float(adj), 6)
    return adjusted


def paired_comparison(
    scores_a: list[float],
    scores_b: list[float],
    *,
    min_independent_groups: int = 6,
) -> dict[str, Any]:
    """Compare two methods on matched independent target groups.

    Returns difference summary, effect size (paired Cohen's d), and Wilcoxon p-value
    ONLY when n >= min_independent_groups; otherwise marks significance as 'inadequate_sample_size'.
    """
    if len(scores_a) != len(scores_b):
        raise ValueError("Paired scores must have equal length")
    n = len(scores_a)
    if n == 0:
        return {"n_groups": 0, "mean_diff": None, "effect_size_dz": None, "p_value": None, "status": "empty"}

    diffs = np.asarray(scores_a, dtype=float) - np.asarray(scores_b, dtype=float)
    mean_diff = float(np.mean(diffs))
    std_diff = float(np.std(diffs, ddof=1)) if n > 1 else 0.0
    dz = (mean_diff / std_diff) if std_diff > 0 else None

    if n < min_independent_groups:
        return {
            "n_groups": n,
            "mean_diff": round(mean_diff, 6),
            "median_diff": round(float(np.median(diffs)), 6),
            "effect_size_dz": round(dz, 6) if dz is not None else None,
            "p_value": None,
            "status": f"exploratory_only_n_lt_{min_independent_groups}",
        }

    if np.all(diffs == 0):
        p_val = 1.0
    else:
        _, p_val = stats.wilcoxon(diffs, zero_method="wilcox")

    return {
        "n_groups": n,
        "mean_diff": round(mean_diff, 6),
        "median_diff": round(float(np.median(diffs)), 6),
        "effect_size_dz": round(dz, 6) if dz is not None else None,
        "p_value": round(float(p_val), 6),
        "status": "tested",
    }


def cohens_kappa(decisions_a: list[str], decisions_b: list[str]) -> float | None:
    """Compute Cohen's kappa inter-rater agreement for two blinded reviewers."""
    if len(decisions_a) != len(decisions_b) or len(decisions_a) == 0:
        return None
    n = len(decisions_a)
    labels = sorted(set(decisions_a) | set(decisions_b))
    p_o = sum(1 for a, b in zip(decisions_a, decisions_b) if a == b) / n
    p_e = sum((decisions_a.count(lbl) / n) * (decisions_b.count(lbl) / n) for lbl in labels)
    if p_e == 1.0:
        return None
    return round((p_o - p_e) / (1.0 - p_e), 6)
