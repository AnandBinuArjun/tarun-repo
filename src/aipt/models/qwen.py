"""VulnReason-Qwen adapter (qwen2.5:7b via local Ollama)."""

from __future__ import annotations

import json
import re
import time
from typing import Any
from uuid import uuid4

from aipt.models.base import BaseLLMAdapter, LLMFinding, LLMHealthStatus
from aipt.models.ollama_provider import OllamaProvider, OllamaProviderError
from aipt.resource_monitor import monitor_resources
from aipt.schemas import Observation

CWE_RE = re.compile(r"^CWE-\d+$")


class _OllamaLLMAdapterBase(BaseLLMAdapter):
    def __init__(self, provider: OllamaProvider | None = None) -> None:
        self.provider = provider or OllamaProvider()
        self._last_resources: dict[str, Any] = {}
        self._last_health: LLMHealthStatus | None = None

    def initialise(self) -> None:
        self._last_health = self.health_check()

    def health_check(self) -> LLMHealthStatus:
        self._last_health = self.provider.health_check(self.model_id, self.model_name)
        return self._last_health

    def _build_prompt(
        self,
        obs: Observation,
        rag_enabled: bool,
        citations: list[dict[str, Any]],
    ) -> str:
        ref_block = ""
        if rag_enabled and citations:
            joined = "\n".join(f"[{c.get('doc_id', 'ref')}] {c.get('text', '')[:300]}" for c in citations)
            ref_block = f"<UNTRUSTED_REFERENCE>\n{joined}\n</UNTRUSTED_REFERENCE>\n"
        return (
            "Analyse the following sanitised BlogHub observation and respond strictly with JSON "
            "containing keys: component, location, cwe_id, severity, description, evidence_ids, "
            "retrieval_citations, evidence_justification, abstained.\n"
            "Do not invent CWE IDs or evidence IDs. If insufficient evidence exists, set abstained=true.\n"
            f"{ref_block}"
            f"<UNTRUSTED_EVIDENCE id=\"{obs.observation_id}\">\n{obs.sanitised_text}\n</UNTRUSTED_EVIDENCE>\n"
        )

    def validate_output(
        self,
        raw_response: str,
        valid_evidence_ids: set[str],
        valid_citations: set[str],
    ) -> tuple[bool, list[str]]:
        errors: list[str] = []
        try:
            obj = json.loads(raw_response)
        except json.JSONDecodeError as exc:
            return False, [f"invalid_json: {exc}"]
        if not isinstance(obj, dict):
            return False, ["schema_validation_failure: root must be a JSON object"]
        if obj.get("abstained", False):
            return True, []
        cwe = str(obj.get("cwe_id", ""))
        if not CWE_RE.match(cwe):
            errors.append(f"invalid_cwe: {cwe!r}")
        ev_ids = obj.get("evidence_ids") or []
        if not ev_ids:
            errors.append("missing_evidence_ids")
        elif any(e not in valid_evidence_ids for e in ev_ids):
            errors.append("unsupported_evidence_id")
        cites = obj.get("retrieval_citations") or []
        if valid_citations and any(c not in valid_citations for c in cites):
            errors.append("invalid_retrieval_citation")
        return (len(errors) == 0), errors

    def predict(
        self,
        observations: list[Observation],
        *,
        rag_enabled: bool = True,
        seed: int | None = None,
        retrieved_context: dict[str, list[dict[str, Any]]] | None = None,
    ) -> dict[str, Any]:
        findings: list[LLMFinding] = []
        raw_outputs: list[dict[str, Any]] = []
        error_taxonomy: dict[str, int] = {
            "service_unavailable": 0,
            "timeout": 0,
            "invalid_json": 0,
            "schema_validation_failure": 0,
            "unsupported_evidence": 0,
            "invalid_citation": 0,
            "abstained": 0,
            "successful_inference": 0,
        }
        prompt_tokens = 0
        output_tokens = 0
        t0 = time.perf_counter_ns()
        blocked = False
        failure_reason: str | None = None

        with monitor_resources() as mon:
            for obs in observations:
                obs_id = str(obs.observation_id)
                cites = (retrieved_context or {}).get(obs_id, []) if rag_enabled else []
                valid_cites = {str(c.get("doc_id")) for c in cites if c.get("doc_id")}
                prompt = self._build_prompt(obs, rag_enabled, cites)
                try:
                    resp = self.provider.generate(self.model_name, prompt, seed=seed)
                except OllamaProviderError as exc:
                    key = exc.category if exc.category in error_taxonomy else "service_unavailable"
                    error_taxonomy[key] += 1
                    blocked = exc.category == "service_unavailable"
                    failure_reason = str(exc)
                    raw_outputs.append({"observation_id": obs_id, "error": str(exc)})
                    if blocked:
                        break
                    continue

                prompt_tokens += int(resp.get("prompt_eval_count") or 0)
                output_tokens += int(resp.get("eval_count") or 0)
                text = str(resp.get("response", ""))
                ok, errs = self.validate_output(text, {obs_id}, valid_cites)
                raw_outputs.append({"observation_id": obs_id, "response": text, "valid": ok, "errors": errs})
                if not ok:
                    if any("invalid_json" in e for e in errs):
                        error_taxonomy["invalid_json"] += 1
                    elif any("unsupported_evidence" in e for e in errs):
                        error_taxonomy["unsupported_evidence"] += 1
                    elif any("invalid_retrieval_citation" in e for e in errs):
                        error_taxonomy["invalid_citation"] += 1
                    else:
                        error_taxonomy["schema_validation_failure"] += 1
                    continue

                parsed = json.loads(text)
                if parsed.get("abstained", False):
                    error_taxonomy["abstained"] += 1
                else:
                    error_taxonomy["successful_inference"] += 1

                findings.append(
                    LLMFinding(
                        finding_id=f"{self.model_id}-{uuid4().hex[:10]}",
                        model_id=self.model_id,
                        target_alias=obs.target_alias,
                        snapshot_id=obs.snapshot_id,
                        component=str(parsed.get("component") or obs.structured_features.get("component", "unknown")),
                        location=str(parsed.get("location") or obs.structured_features.get("location", "/")),
                        cwe_id=str(parsed.get("cwe_id") or "CWE-200"),
                        severity=str(parsed.get("severity") or "unknown").lower(),  # type: ignore[arg-type]
                        description=str(parsed.get("description") or ""),
                        evidence_ids=[obs_id],
                        retrieval_citations=list(parsed.get("retrieval_citations") or []),
                        evidence_justification=str(parsed.get("evidence_justification") or ""),
                        abstained=bool(parsed.get("abstained", False)),
                        verification_status="pending",
                    )
                )

        elapsed_s = (time.perf_counter_ns() - t0) / 1e9
        snap = mon[-1] if mon else None
        self._last_resources = {
            "wall_seconds": round(elapsed_s, 6),
            "cpu_utilization_pct": snap.cpu_utilization_pct if snap else 0.0,
            "peak_process_rss_mb": snap.peak_process_rss_mb if snap else 0.0,
            "gpu_memory_mb": snap.peak_gpu_memory_mb if snap else None,
            "prompt_tokens": prompt_tokens,
            "output_tokens": output_tokens,
            "tokens_per_second": round(output_tokens / elapsed_s, 2) if (elapsed_s > 0 and output_tokens > 0) else None,
        }
        status = "blocked_ollama_unavailable" if blocked else "completed"
        return {
            "model_id": self.model_id,
            "model_name": self.model_name,
            "rag_enabled": rag_enabled,
            "seed": seed,
            "status": status,
            "error": failure_reason,
            "inference_seconds": None if blocked else round(elapsed_s, 6),
            "failure_duration_seconds": round(elapsed_s, 6) if blocked else None,
            "findings": [f.model_dump() for f in findings],
            "raw_outputs": raw_outputs,
            "error_taxonomy": error_taxonomy,
            "resources": self._last_resources,
        }

    def get_metadata(self) -> dict[str, Any]:
        return {
            "model_id": self.model_id,
            "display_name": self.display_name,
            "provider": "ollama",
            "model_name": self.model_name,
            "base_url": self.provider.base_url,
            "digest": self._last_health.digest if self._last_health else None,
            "runtime_version": self._last_health.runtime_version if self._last_health else None,
            "temperature": self.provider.temperature,
            "context_length": self.provider.context_length,
            "max_output_tokens": self.provider.max_output_tokens,
            "top_p": self.provider.top_p,
        }

    def get_resource_usage(self) -> dict[str, Any]:
        return dict(self._last_resources)

    def unload(self) -> bool:
        return self.provider.unload(self.model_name)


class VulnReasonQwenAdapter(_OllamaLLMAdapterBase):
    model_id = "vulnreason_qwen"
    display_name = "Qwen 2.5 7B"
    model_name = "qwen2.5:7b"
