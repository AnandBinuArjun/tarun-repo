"""Versioned Pydantic v2 data contracts and canonical identity utilities for AIPT-RF.

All evidence and retrieved documents are treated strictly as untrusted data.
Unknown labels are explicitly distinct from negative (absent) labels.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SCHEMA_VERSION = "1.0.0"
CANONICAL_IDENTITY_VERSION = "2.0.0"

CWE_PATTERN = re.compile(r"^CWE-\d+$")
CVE_PATTERN = re.compile(r"^CVE-\d{4}-\d{4,}$")
SHA256_PATTERN = re.compile(r"^[a-f0-9]{64}$")


def utc_now() -> datetime:
    """Return a timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def ensure_utc(dt: datetime) -> datetime:
    """Ensure a datetime is timezone-aware UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def canonical_json_bytes(payload: Any) -> bytes:
    """Serialize any JSON-compatible object deterministically for hashing."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def sha256_hex(data: bytes | str) -> str:
    """Compute lowercase hexadecimal SHA-256 digest."""
    raw = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()


class EvidenceType(str, Enum):
    HTTP_RESPONSE = "http_response"
    HEADER_BANNER = "header_banner"
    CONFIG_SNIPPET = "config_snippet"
    SOURCE_SNIPPET = "source_snippet"
    LOG_EXCERPT = "log_excerpt"
    DEPENDENCY_MANIFEST = "dependency_manifest"
    SERVICE_INVENTORY = "service_inventory"


class LabelState(str, Enum):
    """Explicit tri-state label: unknown is NOT negative."""

    PRESENT = "present"
    ABSENT = "absent"
    UNKNOWN = "unknown"


class AdjudicationState(str, Enum):
    """Explicit ground-truth adjudication states (unmatched predictions are pending_review, never FP)."""

    CONFIRMED_PRESENT = "confirmed_present"
    CONFIRMED_ABSENT = "confirmed_absent"
    PENDING_REVIEW = "pending_review"
    DISPUTED = "disputed"
    UNASSESSABLE = "unassessable"


def coerce_adjudication_state(state: AdjudicationState | LabelState | str) -> AdjudicationState:
    """Normalize legacy LabelState or string values into AdjudicationState."""
    val = state.value if isinstance(state, Enum) else str(state).strip().lower()
    mapping = {
        "present": AdjudicationState.CONFIRMED_PRESENT,
        "confirmed_present": AdjudicationState.CONFIRMED_PRESENT,
        "absent": AdjudicationState.CONFIRMED_ABSENT,
        "confirmed_absent": AdjudicationState.CONFIRMED_ABSENT,
        "pending_review": AdjudicationState.PENDING_REVIEW,
        "disputed": AdjudicationState.DISPUTED,
        "unknown": AdjudicationState.UNASSESSABLE,
        "unassessable": AdjudicationState.UNASSESSABLE,
    }
    if val not in mapping:
        raise ValueError(f"Unsupported adjudication state: {state!r}")
    return mapping[val]


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"
    UNKNOWN = "unknown"


class ReviewDecision(str, Enum):
    CONFIRMED = "confirmed"
    REJECTED = "rejected"
    UNKNOWN = "unknown"


class RunMethod(str, Enum):
    MANUAL = "manual"
    RULE_BASELINE = "rule_baseline"
    VULN_FOREST = "vuln_forest"
    VULN_NEURAL = "vuln_neural"
    VULN_REASON = "vuln_reason"


class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class SplitName(str, Enum):
    TRAIN = "train"
    VALIDATION = "validation"
    TEST = "test"


def normalize_component(value: str) -> str:
    """Normalize component strings for canonical matching."""
    return re.sub(r"[\s_\-]+", "_", value.strip().lower()).strip("_")


def normalize_location(value: str) -> str:
    """Normalize location paths/endpoints (POSIX slashes, collapsed spaces, strip trailing slash)."""
    s = value.strip().lower().replace("\\", "/")
    s = re.sub(r"\s+", " ", s)
    if len(s) > 1 and s.endswith("/"):
        s = s.rstrip("/")
    return s


def normalize_cwe(value: str) -> str:
    """Normalize CWE identifier; raises ValueError for unmapped/malformed CWE."""
    cwe_norm = value.strip().upper()
    if not CWE_PATTERN.match(cwe_norm):
        raise ValueError(f"Invalid CWE identifier: {value!r}")
    return cwe_norm


class CanonicalIdentityV2(BaseModel):
    """Canonical finding identity v2 contract with provenance and location aliases."""

    model_config = ConfigDict(extra="forbid")

    identity_version: str = Field(default=CANONICAL_IDENTITY_VERSION)
    target_alias: str = Field(min_length=1, max_length=128)
    snapshot_id: str = Field(min_length=1, max_length=128)
    component: str = Field(min_length=1, max_length=256)
    location: str = Field(min_length=1, max_length=512)
    vulnerability_family: str = Field(min_length=5, max_length=32)
    location_aliases: list[str] = Field(default_factory=list)
    source_observation_ids: list[UUID] = Field(default_factory=list)
    canonical_key: str = Field(default="")

    @field_validator("vulnerability_family")
    @classmethod
    def _val_cwe(cls, v: str) -> str:
        return normalize_cwe(v)

    @model_validator(mode="after")
    def _build_key(self) -> "CanonicalIdentityV2":
        self.canonical_key = build_canonical_key(
            self.target_alias,
            self.snapshot_id,
            self.component,
            self.location,
            self.vulnerability_family,
        )
        return self

    def all_candidate_keys(self) -> set[str]:
        """Return primary canonical key plus any normalized location-alias keys."""
        keys = {self.canonical_key}
        for alias in self.location_aliases:
            keys.add(
                build_canonical_key(
                    self.target_alias,
                    self.snapshot_id,
                    self.component,
                    alias,
                    self.vulnerability_family,
                )
            )
        return keys


def build_canonical_key(
    target_alias: str,
    snapshot_id: str,
    component: str,
    location: str,
    cwe: str,
) -> str:
    """Construct the frozen canonical vulnerability identity key (v2 normalization).

    Identity = target_alias + snapshot_id + component + location + CWE.
    CVE alone is insufficient.
    """
    cwe_norm = normalize_cwe(cwe)
    parts = [
        normalize_component(target_alias),
        normalize_component(snapshot_id),
        normalize_component(component),
        normalize_location(location),
        cwe_norm,
    ]
    return "|".join(parts)


class Observation(BaseModel):
    """Sanitised laboratory security observation (untrusted data)."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    observation_id: UUID = Field(default_factory=uuid4)
    target_alias: str = Field(min_length=1, max_length=128)
    snapshot_id: str = Field(min_length=1, max_length=128)
    family_id: str = Field(min_length=1, max_length=128)
    evidence_type: EvidenceType
    sanitised_text: str = Field(min_length=1, max_length=65536)
    structured_features: dict[str, Any] = Field(default_factory=dict)
    source: str = Field(min_length=1, max_length=256)
    collection_time: datetime = Field(default_factory=utc_now)
    sha256: str = Field(min_length=64, max_length=64)
    is_synthetic: bool = Field(default=False)
    lab_id: str = Field(default="bloghub-lab-01", max_length=128)
    trial_id: str | None = Field(default=None, max_length=128)
    role_context: str | None = Field(default=None, max_length=64)

    @field_validator("collection_time")
    @classmethod
    def _validate_utc(cls, v: datetime) -> datetime:
        return ensure_utc(v)

    @field_validator("sha256")
    @classmethod
    def _validate_sha256_format(cls, v: str) -> str:
        lower = v.lower()
        if not SHA256_PATTERN.match(lower):
            raise ValueError("sha256 must be a 64-character lowercase hex string")
        return lower

    @classmethod
    def compute_content_sha256(
        cls,
        target_alias: str,
        snapshot_id: str,
        family_id: str,
        evidence_type: EvidenceType | str,
        sanitised_text: str,
        structured_features: dict[str, Any],
        source: str,
    ) -> str:
        """Compute deterministic content SHA-256 over immutable observation fields."""
        et_val = evidence_type.value if isinstance(evidence_type, EvidenceType) else str(evidence_type)
        payload = {
            "target_alias": target_alias,
            "snapshot_id": snapshot_id,
            "family_id": family_id,
            "evidence_type": et_val,
            "sanitised_text": sanitised_text,
            "structured_features": structured_features,
            "source": source,
        }
        return sha256_hex(canonical_json_bytes(payload))

    def verify_sha256(self) -> bool:
        """Return True iff self.sha256 matches the deterministic content digest."""
        expected = self.compute_content_sha256(
            target_alias=self.target_alias,
            snapshot_id=self.snapshot_id,
            family_id=self.family_id,
            evidence_type=self.evidence_type,
            sanitised_text=self.sanitised_text,
            structured_features=self.structured_features,
            source=self.source,
        )
        return self.sha256 == expected


class LabelRecord(BaseModel):
    """Observation-level tri-state vulnerability label (present / absent / unknown)."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    observation_id: UUID
    vulnerability_class: str = Field(min_length=5, max_length=32)
    present: LabelState
    independent_verifier: str = Field(min_length=1, max_length=128)
    verification_evidence: str = Field(min_length=1, max_length=4096)

    @field_validator("vulnerability_class")
    @classmethod
    def _validate_cwe(cls, v: str) -> str:
        norm = v.strip().upper()
        if not CWE_PATTERN.match(norm):
            raise ValueError(f"vulnerability_class must match CWE-<digits>, got {v!r}")
        return norm


class Finding(BaseModel):
    """Candidate or verified security finding produced by a model or manual assessor."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    finding_id: UUID = Field(default_factory=uuid4)
    run_id: UUID
    target_alias: str = Field(min_length=1, max_length=128)
    snapshot_id: str = Field(min_length=1, max_length=128)
    component: str = Field(min_length=1, max_length=256)
    location: str = Field(min_length=1, max_length=512)
    cwe: str = Field(min_length=5, max_length=32)
    cve: str | None = Field(default=None, max_length=32)
    severity: Severity = Field(default=Severity.UNKNOWN)
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    evidence_ids: list[UUID] = Field(default_factory=list)
    retrieved_doc_ids: list[str] = Field(default_factory=list)
    rationale: str = Field(min_length=1, max_length=4096)
    abstained: bool = Field(default=False)
    model_version: str = Field(min_length=1, max_length=128)
    identity_version: str = Field(default=CANONICAL_IDENTITY_VERSION)
    location_aliases: list[str] = Field(default_factory=list)
    canonical_key: str = Field(default="")

    @field_validator("cwe")
    @classmethod
    def _validate_cwe(cls, v: str) -> str:
        norm = v.strip().upper()
        if not CWE_PATTERN.match(norm):
            raise ValueError(f"cwe must match CWE-<digits>, got {v!r}")
        return norm

    @field_validator("cve")
    @classmethod
    def _validate_cve(cls, v: str | None) -> str | None:
        if v is None:
            return None
        norm = v.strip().upper()
        if not CVE_PATTERN.match(norm):
            raise ValueError(f"cve must match CVE-YYYY-NNNN+, got {v!r}")
        return norm

    @model_validator(mode="after")
    def _populate_and_check(self) -> "Finding":
        expected_key = build_canonical_key(
            self.target_alias,
            self.snapshot_id,
            self.component,
            self.location,
            self.cwe,
        )
        if not self.canonical_key:
            self.canonical_key = expected_key
        elif self.canonical_key != expected_key:
            raise ValueError(
                f"canonical_key {self.canonical_key!r} does not match expected {expected_key!r}"
            )
        if not self.abstained and len(self.evidence_ids) == 0:
            raise ValueError("Non-abstained findings must cite at least one evidence_id")
        return self


class RawPrediction(BaseModel):
    """Immutable raw model or assessor output before deduplication."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    prediction_id: UUID = Field(default_factory=uuid4)
    run_id: UUID
    observation_id: UUID | None = None
    payload: dict[str, Any]
    sha256: str = Field(min_length=64, max_length=64)
    created_at: datetime = Field(default_factory=utc_now)

    @field_validator("created_at")
    @classmethod
    def _validate_utc(cls, v: datetime) -> datetime:
        return ensure_utc(v)

    @model_validator(mode="before")
    @classmethod
    def _compute_hash_if_missing(cls, data: Any) -> Any:
        if isinstance(data, dict) and "sha256" not in data and "payload" in data:
            data = dict(data)
            data["sha256"] = sha256_hex(canonical_json_bytes(data["payload"]))
        return data


class GroundTruthRecord(BaseModel):
    """Independent ground-truth vulnerability inventory entry (restricted store)."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    truth_id: UUID = Field(default_factory=uuid4)
    target_alias: str = Field(min_length=1, max_length=128)
    snapshot_id: str = Field(min_length=1, max_length=128)
    component: str = Field(min_length=1, max_length=256)
    location: str = Field(min_length=1, max_length=512)
    cwe: str = Field(min_length=5, max_length=32)
    identity_version: str = Field(default=CANONICAL_IDENTITY_VERSION)
    location_aliases: list[str] = Field(default_factory=list)
    canonical_key: str = Field(default="")
    state: AdjudicationState | LabelState
    evidence: dict[str, Any] = Field(default_factory=dict)
    verifier: str = Field(min_length=1, max_length=128)
    created_at: datetime = Field(default_factory=utc_now)

    @field_validator("cwe")
    @classmethod
    def _validate_cwe(cls, v: str) -> str:
        norm = v.strip().upper()
        if not CWE_PATTERN.match(norm):
            raise ValueError(f"cwe must match CWE-<digits>, got {v!r}")
        return norm

    @field_validator("created_at")
    @classmethod
    def _validate_utc(cls, v: datetime) -> datetime:
        return ensure_utc(v)

    @model_validator(mode="after")
    def _populate_key(self) -> "GroundTruthRecord":
        expected = build_canonical_key(
            self.target_alias,
            self.snapshot_id,
            self.component,
            self.location,
            self.cwe,
        )
        if not self.canonical_key:
            self.canonical_key = expected
        elif self.canonical_key != expected:
            raise ValueError("canonical_key mismatch in GroundTruthRecord")
        return self


class ReviewRecord(BaseModel):
    """Append-only blinded human verification review record."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    review_id: UUID = Field(default_factory=uuid4)
    finding_id: UUID
    reviewer_pseudonym: str = Field(min_length=1, max_length=128)
    decision: ReviewDecision
    rationale: str = Field(min_length=3, max_length=4096)
    evidence_ids: list[UUID] = Field(default_factory=list)
    active_seconds: float = Field(ge=0.0)
    location_corrected: str | None = Field(default=None, max_length=512)
    cwe_corrected: str | None = Field(default=None, max_length=32)
    severity_corrected: Severity | None = None
    created_at: datetime = Field(default_factory=utc_now)

    @field_validator("cwe_corrected")
    @classmethod
    def _validate_cwe_corr(cls, v: str | None) -> str | None:
        if v is None:
            return None
        norm = v.strip().upper()
        if not CWE_PATTERN.match(norm):
            raise ValueError(f"cwe_corrected must match CWE-<digits>, got {v!r}")
        return norm

    @field_validator("created_at")
    @classmethod
    def _validate_utc(cls, v: datetime) -> datetime:
        return ensure_utc(v)


class ManualFindingInput(BaseModel):
    """Single finding submitted during a manual baseline assessment."""

    model_config = ConfigDict(extra="forbid")

    component: str = Field(min_length=1, max_length=256)
    location: str = Field(min_length=1, max_length=512)
    cwe: str = Field(min_length=5, max_length=32)
    cve: str | None = Field(default=None, max_length=32)
    severity: Severity = Field(default=Severity.MEDIUM)
    evidence_ids: list[UUID] = Field(min_length=1)
    rationale: str = Field(min_length=3, max_length=4096)

    @field_validator("cwe")
    @classmethod
    def _validate_cwe(cls, v: str) -> str:
        norm = v.strip().upper()
        if not CWE_PATTERN.match(norm):
            raise ValueError(f"Invalid CWE: {v!r}")
        return norm


class ManualBaselineSubmission(BaseModel):
    """Locked manual assessment submission on identical evidence."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    submission_id: UUID = Field(default_factory=uuid4)
    target_alias: str = Field(min_length=1, max_length=128)
    snapshot_id: str = Field(min_length=1, max_length=128)
    assessor_id: str = Field(min_length=1, max_length=128)
    expertise_level: str = Field(min_length=1, max_length=64)
    time_budget_seconds: float = Field(gt=0.0)
    active_seconds: float = Field(ge=0.0)
    elapsed_seconds: float = Field(ge=0.0)
    findings: list[ManualFindingInput] = Field(default_factory=list)
    submitted_at: datetime = Field(default_factory=utc_now)
    locked: bool = Field(default=True)

    @field_validator("submitted_at")
    @classmethod
    def _validate_utc(cls, v: datetime) -> datetime:
        return ensure_utc(v)


class SplitManifest(BaseModel):
    """Frozen group-split manifest keyed by target family / snapshot lineage."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    dataset_version_id: UUID = Field(default_factory=uuid4)
    manifest_hash: str = Field(min_length=64, max_length=64)
    group_by: str = Field(default="family_id")
    seed: int
    train_groups: list[str]
    validation_groups: list[str]
    test_groups: list[str]
    observation_splits: dict[str, SplitName]
    created_at: datetime = Field(default_factory=utc_now)
    is_synthetic: bool = Field(default=False)

    @model_validator(mode="after")
    def _check_disjoint_groups(self) -> "SplitManifest":
        t = set(self.train_groups)
        v = set(self.validation_groups)
        te = set(self.test_groups)
        if (t & v) or (t & te) or (v & te):
            raise ValueError("Group split leakage detected: train/validation/test groups must be disjoint")
        return self


class RAGCandidateFinding(BaseModel):
    """Structured finding schema expected from VulnReason local LLM JSON output."""

    model_config = ConfigDict(extra="forbid")

    component: str = Field(min_length=1, max_length=256)
    location: str = Field(min_length=1, max_length=512)
    cwe: str = Field(min_length=5, max_length=32)
    cve: str | None = Field(default=None, max_length=32)
    severity: Severity = Field(default=Severity.UNKNOWN)
    evidence_ids: list[UUID] = Field(min_length=1)
    retrieved_doc_ids: list[str] = Field(default_factory=list)
    rationale: str = Field(min_length=3, max_length=4096)

    @field_validator("cwe")
    @classmethod
    def _validate_cwe(cls, v: str) -> str:
        norm = v.strip().upper()
        if not CWE_PATTERN.match(norm):
            raise ValueError(f"Invalid CWE in RAG output: {v!r}")
        return norm


class RAGResponseSchema(BaseModel):
    """Strict JSON schema for VulnReason inference response."""

    model_config = ConfigDict(extra="forbid")

    abstained: bool
    insufficient_evidence_reason: str | None = Field(default=None, max_length=1024)
    findings: list[RAGCandidateFinding] = Field(default_factory=list)

    @model_validator(mode="after")
    def _validate_abstention_logic(self) -> "RAGResponseSchema":
        if self.abstained and len(self.findings) > 0:
            raise ValueError("Abstained RAG response must not contain findings")
        if not self.abstained and len(self.findings) == 0:
            raise ValueError("Non-abstained RAG response must contain at least one finding")
        return self


class RunRecord(BaseModel):
    """Metadata and timing record for a single experimental run."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    run_id: UUID = Field(default_factory=uuid4)
    experiment_id: UUID
    method: RunMethod
    model_version: str
    seed: int | None = None
    status: RunStatus = Field(default=RunStatus.PENDING)
    wall_seconds: float | None = Field(default=None, ge=0.0)
    peak_memory_mb: float | None = Field(default=None, ge=0.0)
    failure_count: int = Field(default=0, ge=0)
    started_at: datetime = Field(default_factory=utc_now)
    finished_at: datetime | None = None


class MetricRecord(BaseModel):
    """Computed evaluation metric with explicit denominator (null if undefined)."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default=SCHEMA_VERSION)
    experiment_id: UUID
    run_id: UUID | None = None
    name: str = Field(min_length=1, max_length=128)
    value: float | None = None
    denominator: int = Field(ge=0)
    scope: str = Field(default="aggregate")
    computed_at: datetime = Field(default_factory=utc_now)


def deduplicate_findings(findings: list[Finding]) -> list[Finding]:
    """Deduplicate findings by canonical_key within a run, merging evidence_ids and doc IDs.

    Raw predictions remain untouched; this produces the canonical deduplicated finding set.
    """
    by_key: dict[str, Finding] = {}
    for f in findings:
        if f.abstained:
            continue
        existing = by_key.get(f.canonical_key)
        if existing is None:
            by_key[f.canonical_key] = f.model_copy(deep=True)
        else:
            merged_ev = list(dict.fromkeys([*existing.evidence_ids, *f.evidence_ids]))
            merged_docs = list(dict.fromkeys([*existing.retrieved_doc_ids, *f.retrieved_doc_ids]))
            best_conf = existing.confidence
            if f.confidence is not None:
                best_conf = f.confidence if best_conf is None else max(best_conf, f.confidence)
            by_key[f.canonical_key] = existing.model_copy(
                update={
                    "evidence_ids": merged_ev,
                    "retrieved_doc_ids": merged_docs,
                    "confidence": best_conf,
                }
            )
    return list(by_key.values())
