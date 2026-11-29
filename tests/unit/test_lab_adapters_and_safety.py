"""Unit tests for Phase 4-5 lab safety policy, offline adapters, and Cohen's kappa."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from aipt.adapters import parse_nmap_xml, parse_zap_json
from aipt.safety import KillSwitchEngagedError, LabScopePolicy, ScopeViolationError
from aipt.statistics import cohens_kappa


def test_lab_scope_policy_and_kill_switch(monkeypatch: pytest.MonkeyPatch) -> None:
    policy = LabScopePolicy()
    policy.check_ip_isolated("127.0.0.1")
    policy.check_ip_isolated("192.168.56.20")

    with pytest.raises(ScopeViolationError):
        policy.check_ip_isolated("8.8.8.8")
    with pytest.raises(ScopeViolationError):
        policy.check_ip_isolated("example.com")
    with pytest.raises(ScopeViolationError):
        policy.check_target_alias("prod-bank-api", allow_synthetic=False)

    monkeypatch.setenv("AIPT_KILL_SWITCH", "1")
    with pytest.raises(KillSwitchEngagedError):
        policy.check_ip_isolated("127.0.0.1")


def test_offline_nmap_and_zap_adapters(tmp_path: Path) -> None:
    nmap_xml = tmp_path / "nmap.xml"
    nmap_xml.write_text(
        "<nmaprun><host><ports><port protocol='tcp' portid='80'>"
        "<state state='open'/><service name='http' product='Apache' version='2.4'/>"
        "</port></ports></host></nmaprun>",
        encoding="utf-8",
    )
    obs_nmap = parse_nmap_xml(nmap_xml, target_alias="dvwa-lab-01", snapshot_id="s1", family_id="fam-dvwa", is_synthetic=True)
    assert len(obs_nmap) == 1
    assert obs_nmap[0].verify_sha256()
    assert obs_nmap[0].structured_features["location"] == "tcp/80"

    zap_json = tmp_path / "zap.json"
    zap_json.write_text(
        json.dumps(
            {
                "site": [
                    {
                        "alerts": [
                            {
                                "name": "SQL Injection",
                                "instances": [{"uri": "/login", "method": "POST", "param": "user", "evidence": "SQL syntax"}],
                            }
                        ]
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    obs_zap = parse_zap_json(zap_json, target_alias="dvwa-lab-01", snapshot_id="s1", family_id="fam-dvwa", is_synthetic=True)
    assert len(obs_zap) == 1
    assert obs_zap[0].verify_sha256()
    assert obs_zap[0].structured_features["location"] == "/login"


def test_cohens_kappa_agreement() -> None:
    assert cohens_kappa(["confirmed", "rejected", "confirmed"], ["confirmed", "rejected", "confirmed"]) == 1.0
    assert cohens_kappa([], []) is None
