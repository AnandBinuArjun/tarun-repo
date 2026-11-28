"""Grouped dataset splitting by target family or snapshot lineage.

Prevents group leakage and near-duplicate cross-split leakage.
"""

from __future__ import annotations

import math
import random
from collections import defaultdict

from aipt.ingest import normalize_for_near_dup
from aipt.schemas import Observation, SplitManifest, SplitName, canonical_json_bytes, sha256_hex


class SplitError(ValueError):
    """Raised when grouped splitting cannot satisfy isolation constraints."""


def create_grouped_split(
    observations: list[Observation],
    *,
    seed: int = 42,
    train_ratio: float = 0.60,
    val_ratio: float = 0.20,
    test_ratio: float = 0.20,
    group_by: str = "family_id",
) -> SplitManifest:
    """Split observations into disjoint train/validation/test sets by group_by field.

    Raises SplitError if fewer than 3 distinct groups exist or if cross-split
    identical/near-identical content digests exist.
    """
    if not math.isclose(train_ratio + val_ratio + test_ratio, 1.0, rel_tol=1e-6):
        raise SplitError("Split ratios must sum to 1.0")
    if group_by not in {"family_id", "snapshot_id", "target_alias"}:
        raise SplitError(f"Unsupported group_by field: {group_by!r}")
    if not observations:
        raise SplitError("Cannot split empty observation list")

    groups_to_obs: dict[str, list[Observation]] = defaultdict(list)
    for obs in observations:
        grp = getattr(obs, group_by)
        groups_to_obs[grp].append(obs)

    group_names = sorted(groups_to_obs.keys())
    if len(group_names) < 3:
        raise SplitError(
            f"At least 3 independent {group_by} groups are required for train/validation/test split; got {len(group_names)}"
        )

    rng = random.Random(seed)
    rng.shuffle(group_names)

    n_groups = len(group_names)
    n_val = max(1, round(n_groups * val_ratio))
    n_test = max(1, round(n_groups * test_ratio))
    n_train = n_groups - n_val - n_test
    if n_train < 1:
        n_train = 1
        remaining = n_groups - 1
        n_val = max(1, remaining // 2)
        n_test = remaining - n_val

    train_groups = sorted(group_names[:n_train])
    val_groups = sorted(group_names[n_train : n_train + n_val])
    test_groups = sorted(group_names[n_train + n_val :])

    obs_splits: dict[str, SplitName] = {}
    norm_text_by_split: dict[SplitName, set[str]] = {
        SplitName.TRAIN: set(),
        SplitName.VALIDATION: set(),
        SplitName.TEST: set(),
    }

    for split_name, grp_list in [
        (SplitName.TRAIN, train_groups),
        (SplitName.VALIDATION, val_groups),
        (SplitName.TEST, test_groups),
    ]:
        for grp in grp_list:
            for obs in groups_to_obs[grp]:
                obs_splits[str(obs.observation_id)] = split_name
                norm_text_by_split[split_name].add(normalize_for_near_dup(obs.sanitised_text))

    # Cross-split identical normalized text leakage check
    if (
        (norm_text_by_split[SplitName.TRAIN] & norm_text_by_split[SplitName.VALIDATION])
        or (norm_text_by_split[SplitName.TRAIN] & norm_text_by_split[SplitName.TEST])
        or (norm_text_by_split[SplitName.VALIDATION] & norm_text_by_split[SplitName.TEST])
    ):
        raise SplitError("Near-duplicate normalized observation text detected across splits")

    manifest_payload = {
        "group_by": group_by,
        "seed": seed,
        "train_groups": train_groups,
        "validation_groups": val_groups,
        "test_groups": test_groups,
        "observation_splits": {k: v.value for k, v in sorted(obs_splits.items())},
    }
    manifest_hash = sha256_hex(canonical_json_bytes(manifest_payload))
    is_synthetic = any(o.is_synthetic for o in observations)

    return SplitManifest(
        manifest_hash=manifest_hash,
        group_by=group_by,
        seed=seed,
        train_groups=train_groups,
        validation_groups=val_groups,
        test_groups=test_groups,
        observation_splits=obs_splits,
        is_synthetic=is_synthetic,
    )
