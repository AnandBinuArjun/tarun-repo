"""Generate clearly marked synthetic smoke-test fixtures with valid SHA-256 digests.

WARNING: Synthetic fixtures are for software smoke testing only, NEVER research evidence.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

from aipt.schemas import (
    EvidenceType,
    GroundTruthRecord,
    LabelRecord,
    LabelState,
    Observation,
    build_canonical_key,
    canonical_json_bytes,
    sha256_hex,
)

FIXED_TIME = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


def _uuid(n: int) -> UUID:
    return UUID(f"00000000-0000-4000-8000-{n:012d}")


def generate_fixtures(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    knowledge_dir = out_dir / "synthetic_knowledge"
    knowledge_dir.mkdir(parents=True, exist_ok=True)

    raw_obs = [
        # Family 1: dvwa-fam (vulnerable + patched control)
        {
            "id": 1,
            "target_alias": "dvwa-lab-01",
            "snapshot_id": "snap-dvwa-vuln-v1",
            "family_id": "fam-dvwa",
            "evidence_type": EvidenceType.SOURCE_SNIPPET,
            "sanitised_text": "SELECT first_name, last_name FROM users WHERE user_id = '$id' concatenated directly without prepared statement.",
            "structured_features": {"language": "php", "has_user_input": True, "uses_prepared_stmt": False, "status_code": 200},
            "source": "sanitised_code_review_export",
            "cwe": "CWE-89",
            "present": LabelState.PRESENT,
            "component": "sqli_module",
            "location": "/vulnerabilities/sqli/source/low.php",
        },
        {
            "id": 2,
            "target_alias": "dvwa-lab-01",
            "snapshot_id": "snap-dvwa-patched-v2",
            "family_id": "fam-dvwa",
            "evidence_type": EvidenceType.SOURCE_SNIPPET,
            "sanitised_text": "Prepared statement PDO::prepare('SELECT first_name, last_name FROM users WHERE user_id = :id') with bound integer parameter.",
            "structured_features": {"language": "php", "has_user_input": True, "uses_prepared_stmt": True, "status_code": 200},
            "source": "sanitised_code_review_export",
            "cwe": "CWE-89",
            "present": LabelState.ABSENT,
            "component": "sqli_module",
            "location": "/vulnerabilities/sqli/source/high.php",
        },
        # Family 2: juiceshop-fam
        {
            "id": 3,
            "target_alias": "juiceshop-lab-01",
            "snapshot_id": "snap-js-vuln-v1",
            "family_id": "fam-juiceshop",
            "evidence_type": EvidenceType.HTTP_RESPONSE,
            "sanitised_text": "Reflected search query parameter q rendered unescaped inside innerHTML DOM sink in search results template.",
            "structured_features": {"language": "typescript", "has_user_input": True, "uses_output_encoding": False, "status_code": 200},
            "source": "sanitised_http_trace",
            "cwe": "CWE-79",
            "present": LabelState.PRESENT,
            "component": "search_component",
            "location": "/#/search?q=",
        },
        {
            "id": 4,
            "target_alias": "juiceshop-lab-01",
            "snapshot_id": "snap-js-patched-v2",
            "family_id": "fam-juiceshop",
            "evidence_type": EvidenceType.HTTP_RESPONSE,
            "sanitised_text": "Search query parameter q sanitized via DomSanitizer and HTML entity encoding before rendering.",
            "structured_features": {"language": "typescript", "has_user_input": True, "uses_output_encoding": True, "status_code": 200},
            "source": "sanitised_http_trace",
            "cwe": "CWE-79",
            "present": LabelState.ABSENT,
            "component": "search_component",
            "location": "/#/search?q=",
        },
        # Family 3: webgoat-fam
        {
            "id": 5,
            "target_alias": "webgoat-lab-01",
            "snapshot_id": "snap-wg-vuln-v1",
            "family_id": "fam-webgoat",
            "evidence_type": EvidenceType.SOURCE_SNIPPET,
            "sanitised_text": "File download handler joins basePath with user-supplied filename parameter without canonical path check or traversal filter.",
            "structured_features": {"language": "java", "has_user_input": True, "uses_path_canonicalization": False, "status_code": 200},
            "source": "sanitised_code_review_export",
            "cwe": "CWE-22",
            "present": LabelState.PRESENT,
            "component": "lesson_upload",
            "location": "/PathTraversal/profile-upload",
        },
        {
            "id": 6,
            "target_alias": "webgoat-lab-01",
            "snapshot_id": "snap-wg-unk-v1",
            "family_id": "fam-webgoat",
            "evidence_type": EvidenceType.LOG_EXCERPT,
            "sanitised_text": "Truncated application log showing HTTP 500 error during file handler initialization; source code unavailable.",
            "structured_features": {"language": "java", "has_user_input": False, "uses_path_canonicalization": False, "status_code": 500},
            "source": "sanitised_app_log",
            "cwe": "CWE-22",
            "present": LabelState.UNKNOWN,
            "component": "lesson_init",
            "location": "/PathTraversal/init",
        },
        # Family 4: config-fam
        {
            "id": 7,
            "target_alias": "config-lab-01",
            "snapshot_id": "snap-cfg-vuln-v1",
            "family_id": "fam-config",
            "evidence_type": EvidenceType.CONFIG_SNIPPET,
            "sanitised_text": "Hardcoded default database credential placeholder in legacy service configuration file with weak password policy.",
            "structured_features": {"language": "yaml", "has_user_input": False, "uses_secret_manager": False, "status_code": 0},
            "source": "sanitised_config_export",
            "cwe": "CWE-798",
            "present": LabelState.PRESENT,
            "component": "db_config",
            "location": "/etc/app/config.yml",
        },
        # Family 5: api-fam (validation split)
        {
            "id": 8,
            "target_alias": "api-lab-01",
            "snapshot_id": "snap-api-vuln-v1",
            "family_id": "fam-api",
            "evidence_type": EvidenceType.SOURCE_SNIPPET,
            "sanitised_text": "Order lookup endpoint builds SQL query via string formatting f'SELECT * FROM orders WHERE id={order_id}'.",
            "structured_features": {"language": "python", "has_user_input": True, "uses_prepared_stmt": False, "status_code": 200},
            "source": "sanitised_code_review_export",
            "cwe": "CWE-89",
            "present": LabelState.PRESENT,
            "component": "orders_api",
            "location": "/api/v1/orders",
        },
        {
            "id": 9,
            "target_alias": "api-lab-01",
            "snapshot_id": "snap-api-patched-v2",
            "family_id": "fam-api",
            "evidence_type": EvidenceType.SOURCE_SNIPPET,
            "sanitised_text": "Order lookup endpoint uses SQLAlchemy parameterized bindparam('order_id') with integer type validation.",
            "structured_features": {"language": "python", "has_user_input": True, "uses_prepared_stmt": True, "status_code": 200},
            "source": "sanitised_code_review_export",
            "cwe": "CWE-89",
            "present": LabelState.ABSENT,
            "component": "orders_api",
            "location": "/api/v2/orders",
        },
        # Family 6: portal-fam (test split)
        {
            "id": 10,
            "target_alias": "portal-lab-01",
            "snapshot_id": "snap-portal-vuln-v1",
            "family_id": "fam-portal",
            "evidence_type": EvidenceType.HTTP_RESPONSE,
            "sanitised_text": "Comment field echoes raw script tag payload in HTML response without Content-Security-Policy or escaping.",
            "structured_features": {"language": "javascript", "has_user_input": True, "uses_output_encoding": False, "status_code": 200},
            "source": "sanitised_http_trace",
            "cwe": "CWE-79",
            "present": LabelState.PRESENT,
            "component": "comments_view",
            "location": "/portal/comments",
        },
        {
            "id": 11,
            "target_alias": "portal-lab-01",
            "snapshot_id": "snap-portal-patched-v2",
            "family_id": "fam-portal",
            "evidence_type": EvidenceType.CONFIG_SNIPPET,
            "sanitised_text": "Secrets loaded exclusively from runtime environment vault; no hardcoded credentials in repository config.",
            "structured_features": {"language": "yaml", "has_user_input": False, "uses_secret_manager": True, "status_code": 0},
            "source": "sanitised_config_export",
            "cwe": "CWE-798",
            "present": LabelState.ABSENT,
            "component": "auth_config",
            "location": "/etc/portal/auth.yml",
        },
    ]

    observations = []
    labels = []
    truth = []
    for item in raw_obs:
        obs_id = _uuid(item["id"])
        sf = dict(item["structured_features"])
        sf["component"] = item["component"]
        sf["location"] = item["location"]
        digest = Observation.compute_content_sha256(
            target_alias=item["target_alias"],
            snapshot_id=item["snapshot_id"],
            family_id=item["family_id"],
            evidence_type=item["evidence_type"],
            sanitised_text=item["sanitised_text"],
            structured_features=sf,
            source=item["source"],
        )
        obs = Observation(
            observation_id=obs_id,
            target_alias=item["target_alias"],
            snapshot_id=item["snapshot_id"],
            family_id=item["family_id"],
            evidence_type=item["evidence_type"],
            sanitised_text=item["sanitised_text"],
            structured_features=sf,
            source=item["source"],
            collection_time=FIXED_TIME,
            sha256=digest,
            is_synthetic=True,
        )
        observations.append(obs.model_dump(mode="json"))

        lbl = LabelRecord(
            observation_id=obs_id,
            vulnerability_class=item["cwe"],
            present=item["present"],
            independent_verifier="synthetic_fixture_generator",
            verification_evidence=f"SYNTHETIC SMOKE TEST LABEL for {item['snapshot_id']}",
        )
        labels.append(lbl.model_dump(mode="json"))

        gt = GroundTruthRecord(
            truth_id=_uuid(1000 + item["id"]),
            target_alias=item["target_alias"],
            snapshot_id=item["snapshot_id"],
            component=item["component"],
            location=item["location"],
            cwe=item["cwe"],
            canonical_key=build_canonical_key(
                item["target_alias"],
                item["snapshot_id"],
                item["component"],
                item["location"],
                item["cwe"],
            ),
            state=item["present"],
            evidence={"observation_id": str(obs_id), "synthetic": True},
            verifier="synthetic_fixture_generator",
            created_at=FIXED_TIME,
        )
        truth.append(gt.model_dump(mode="json"))

    (out_dir / "synthetic_observations.json").write_text(
        json.dumps({"synthetic_warning": "FOR SMOKE TESTS ONLY", "observations": observations}, indent=2),
        encoding="utf-8",
    )
    (out_dir / "synthetic_labels.json").write_text(
        json.dumps({"synthetic_warning": "FOR SMOKE TESTS ONLY", "labels": labels}, indent=2),
        encoding="utf-8",
    )
    (out_dir / "synthetic_ground_truth.json").write_text(
        json.dumps({"synthetic_warning": "FOR SMOKE TESTS ONLY", "ground_truth": truth}, indent=2),
        encoding="utf-8",
    )

    cwe_docs = [
        {
            "doc_id": "CWE-89-DEF-001",
            "title": "CWE-89: Improper Neutralization of Special Elements used in an SQL Command",
            "source": "MITRE CWE Defensive Reference (Synthetic Excerpt)",
            "text": "SQL injection occurs when untrusted input is concatenated into SQL queries without parameterized queries or prepared statements.",
        },
        {
            "doc_id": "CWE-79-DEF-001",
            "title": "CWE-79: Improper Neutralization of Input During Web Page Generation (XSS)",
            "source": "MITRE CWE Defensive Reference (Synthetic Excerpt)",
            "text": "Cross-site scripting occurs when user-controlled input is rendered in HTML or DOM sinks such as innerHTML without context-aware output encoding.",
        },
        {
            "doc_id": "CWE-22-DEF-001",
            "title": "CWE-22: Improper Limitation of a Pathname to a Restricted Directory",
            "source": "MITRE CWE Defensive Reference (Synthetic Excerpt)",
            "text": "Path traversal occurs when user-supplied file paths are joined to a base directory without canonicalization and boundary enforcement.",
        },
        {
            "doc_id": "CWE-798-DEF-001",
            "title": "CWE-798: Use of Hard-coded Credentials",
            "source": "MITRE CWE Defensive Reference (Synthetic Excerpt)",
            "text": "Hardcoded credentials in configuration files or source code expose systems; store secrets in a dedicated secret manager or environment vault.",
        },
    ]
    for doc in cwe_docs:
        doc["sha256"] = sha256_hex(canonical_json_bytes({"doc_id": doc["doc_id"], "text": doc["text"]}))

    (knowledge_dir / "cwe_reference.json").write_text(
        json.dumps({"synthetic_warning": "DEFENSIVE REFERENCE FOR SMOKE TESTS", "documents": cwe_docs}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    generate_fixtures(Path("data/fixtures"))
    print("Generated synthetic fixtures in data/fixtures")
