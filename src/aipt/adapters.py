"""Offline read-only evidence import adapters (Nmap XML, OWASP ZAP JSON).

Parsing offline exports NEVER executes any scanner or network activity.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from aipt.ingest import contains_unsanitised_secret
from aipt.schemas import EvidenceType, Observation


def parse_nmap_xml(
    xml_path: Path,
    *,
    target_alias: str,
    snapshot_id: str,
    family_id: str,
    is_synthetic: bool = False,
) -> list[Observation]:
    """Parse an offline Nmap XML export into sanitised SERVICE_INVENTORY Observations."""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    observations: list[Observation] = []

    for host in root.findall("host"):
        for port in host.findall("./ports/port"):
            port_id = port.attrib.get("portid", "unknown")
            proto = port.attrib.get("protocol", "tcp")
            state_el = port.find("state")
            state = state_el.attrib.get("state", "unknown") if state_el is not None else "unknown"
            svc_el = port.find("service")
            svc_name = svc_el.attrib.get("name", "unknown") if svc_el is not None else "unknown"
            product = svc_el.attrib.get("product", "") if svc_el is not None else ""
            version = svc_el.attrib.get("version", "") if svc_el is not None else ""

            text = f"Port {port_id}/{proto} state={state} service={svc_name} product={product} version={version}".strip()
            if contains_unsanitised_secret(text):
                continue

            sf: dict[str, Any] = {
                "port": int(port_id) if port_id.isdigit() else port_id,
                "protocol": proto,
                "service": svc_name,
                "component": svc_name,
                "location": f"{proto}/{port_id}",
                "status_code": 0,
            }
            digest = Observation.compute_content_sha256(
                target_alias=target_alias,
                snapshot_id=snapshot_id,
                family_id=family_id,
                evidence_type=EvidenceType.SERVICE_INVENTORY,
                sanitised_text=text,
                structured_features=sf,
                source="nmap_xml_export",
            )
            observations.append(
                Observation(
                    target_alias=target_alias,
                    snapshot_id=snapshot_id,
                    family_id=family_id,
                    evidence_type=EvidenceType.SERVICE_INVENTORY,
                    sanitised_text=text,
                    structured_features=sf,
                    source="nmap_xml_export",
                    sha256=digest,
                    is_synthetic=is_synthetic,
                )
            )
    return observations


def parse_zap_json(
    json_path: Path,
    *,
    target_alias: str,
    snapshot_id: str,
    family_id: str,
    is_synthetic: bool = False,
) -> list[Observation]:
    """Parse an offline OWASP ZAP JSON export into sanitised HTTP_RESPONSE Observations (verdicts stripped)."""
    data = json.loads(json_path.read_text(encoding="utf-8"))
    sites = data.get("site", [])
    observations: list[Observation] = []

    for site in sites:
        for alert in site.get("alerts", []):
            # Strip scanner verdict/CWE labels from model input to prevent answer-key leakage
            for inst in alert.get("instances", []):
                uri = str(inst.get("uri", "/"))
                method = str(inst.get("method", "GET"))
                param = str(inst.get("param", ""))
                evidence_snippet = str(inst.get("evidence", ""))
                text = f"HTTP {method} {uri} param={param} evidence={evidence_snippet}".strip()
                if not text or contains_unsanitised_secret(text):
                    continue

                sf: dict[str, Any] = {
                    "method": method,
                    "has_user_input": bool(param),
                    "component": str(alert.get("name", "http_endpoint"))[:64],
                    "location": uri,
                    "status_code": 200,
                }
                digest = Observation.compute_content_sha256(
                    target_alias=target_alias,
                    snapshot_id=snapshot_id,
                    family_id=family_id,
                    evidence_type=EvidenceType.HTTP_RESPONSE,
                    sanitised_text=text,
                    structured_features=sf,
                    source="zap_json_export",
                )
                observations.append(
                    Observation(
                        target_alias=target_alias,
                        snapshot_id=snapshot_id,
                        family_id=family_id,
                        evidence_type=EvidenceType.HTTP_RESPONSE,
                        sanitised_text=text,
                        structured_features=sf,
                        source="zap_json_export",
                        sha256=digest,
                        is_synthetic=is_synthetic,
                    )
                )
    return observations
