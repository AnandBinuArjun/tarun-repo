"""Post-inference deterministic verification engine (SUPPORTED / INCONCLUSIVE / REJECTED)."""

from __future__ import annotations

import time
from typing import Any, Literal

from pydantic import BaseModel

from aipt.models.base import LLMFinding
from aipt.schemas import Observation, build_canonical_key
from aipt.verification.rules import CWE_INDICATOR_RULES, RULE_VERSION


class VerificationResult(BaseModel):
    finding_id: str
    model_id: str
    canonical_key: str
    rule_version: str = RULE_VERSION
    decision: Literal["SUPPORTED", "INCONCLUSIVE", "REJECTED"]
    evidence_hashes: list[str]
    rationale: str
    duration_seconds: float


class DeterministicVerificationEngine:
    """Applies identical versioned verification rules to all independent LLM models."""

    def __init__(self, expected_target: str = "bloghub-lab-01") -> None:
        self.expected_target = expected_target
        self.rule_version = RULE_VERSION

    def verify_batch(
        self,
        findings: list[LLMFinding],
        observations: list[Observation],
        *,
        expected_snapshot_id: str | None = None,
    ) -> dict[str, Any]:
        obs_map = {str(o.observation_id): o for o in observations}
        seen_keys: set[str] = set()
        results: list[VerificationResult] = []
        supported: list[LLMFinding] = []
        inconclusive: list[LLMFinding] = []
        rejected: list[LLMFinding] = []

        for f in findings:
            t0 = time.perf_counter_ns()
            ckey = build_canonical_key(f.target_alias, f.snapshot_id, f.component, f.location, f.cwe_id)
            ev_hashes: list[str] = []

            if f.abstained:
                res = VerificationResult(
                    finding_id=f.finding_id,
                    model_id=f.model_id,
                    canonical_key=ckey,
                    decision="INCONCLUSIVE",
                    evidence_hashes=[],
                    rationale="Model abstained due to insufficient evidence.",
                    duration_seconds=round((time.perf_counter_ns() - t0) / 1e9, 6),
                )
                f.verification_status = "inconclusive"
                inconclusive.append(f)
                results.append(res)
                continue

            if f.target_alias != self.expected_target:
                res = VerificationResult(
                    finding_id=f.finding_id,
                    model_id=f.model_id,
                    canonical_key=ckey,
                    decision="REJECTED",
                    evidence_hashes=[],
                    rationale=f"Out-of-scope target_alias {f.target_alias!r} (expected {self.expected_target!r}).",
                    duration_seconds=round((time.perf_counter_ns() - t0) / 1e9, 6),
                )
                f.verification_status = "rejected"
                rejected.append(f)
                results.append(res)
                continue

            if expected_snapshot_id and f.snapshot_id != expected_snapshot_id:
                res = VerificationResult(
                    finding_id=f.finding_id,
                    model_id=f.model_id,
                    canonical_key=ckey,
                    decision="REJECTED",
                    evidence_hashes=[],
                    rationale=f"Snapshot mismatch: {f.snapshot_id!r} != {expected_snapshot_id!r}.",
                    duration_seconds=round((time.perf_counter_ns() - t0) / 1e9, 6),
                )
                f.verification_status = "rejected"
                rejected.append(f)
                results.append(res)
                continue

            if not f.evidence_ids or any(eid not in obs_map for eid in f.evidence_ids):
                res = VerificationResult(
                    finding_id=f.finding_id,
                    model_id=f.model_id,
                    canonical_key=ckey,
                    decision="REJECTED",
                    evidence_hashes=[],
                    rationale="Missing or unknown evidence_ids referenced by finding.",
                    duration_seconds=round((time.perf_counter_ns() - t0) / 1e9, 6),
                )
                f.verification_status = "rejected"
                rejected.append(f)
                results.append(res)
                continue

            if ckey in seen_keys:
                res = VerificationResult(
                    finding_id=f.finding_id,
                    model_id=f.model_id,
                    canonical_key=ckey,
                    decision="REJECTED",
                    evidence_hashes=[obs_map[eid].sha256 for eid in f.evidence_ids],
                    rationale="Duplicate canonical finding key within run.",
                    duration_seconds=round((time.perf_counter_ns() - t0) / 1e9, 6),
                )
                f.verification_status = "rejected"
                rejected.append(f)
                results.append(res)
                continue
            seen_keys.add(ckey)

            linked_obs = [obs_map[eid] for eid in f.evidence_ids]
            ev_hashes = [o.sha256 for o in linked_obs]
            combined_text = " ".join(o.sanitised_text.lower() for o in linked_obs)
            indicators = CWE_INDICATOR_RULES.get(f.cwe_id)
            if indicators and any(tok in combined_text for tok in indicators):
                decision: Literal["SUPPORTED", "INCONCLUSIVE", "REJECTED"] = "SUPPORTED"
                rationale = f"Deterministic rule match ({self.rule_version}) for {f.cwe_id} in linked sanitised evidence."
                f.verification_status = "supported"
                supported.append(f)
            else:
                decision = "INCONCLUSIVE"
                rationale = f"No deterministic indicator token matched {f.cwe_id}; retained for human adjudication."
                f.verification_status = "inconclusive"
                inconclusive.append(f)

            results.append(
                VerificationResult(
                    finding_id=f.finding_id,
                    model_id=f.model_id,
                    canonical_key=ckey,
                    decision=decision,
                    evidence_hashes=ev_hashes,
                    rationale=rationale,
                    duration_seconds=round((time.perf_counter_ns() - t0) / 1e9, 6),
                )
            )

        return {
            "rule_version": self.rule_version,
            "counts": {
                "supported": len(supported),
                "inconclusive": len(inconclusive),
                "rejected": len(rejected),
            },
            "results": [r.model_dump() for r in results],
            "supported": [f.model_dump() for f in supported],
            "inconclusive": [f.model_dump() for f in inconclusive],
            "rejected": [f.model_dump() for f in rejected],
        }
