# Isolated Laboratory Protocol

## Network Topology (Host-Only)
```
[Host Workstation: AIPT-RF API/UI/Ollama (127.0.0.1)]
          |
  (Host-Only Virtual Network: 192.168.56.0/24 — NO NAT, NO Bridged Adapter, NO Default Gateway)
          |-- 192.168.56.10 : Kali Linux Assessor VM (manual baseline only)
          |-- 192.168.56.20 : DVWA (pinned image + snapshot ID)
          |-- 192.168.56.21 : OWASP Juice Shop (pinned image + snapshot ID)
          |-- 192.168.56.22 : OWASP WebGoat (pinned image + snapshot ID)
          |-- 192.168.56.23 : Metasploitable 2 (optional, pinned snapshot ID)
```

## Safety Controls & Kill Switch
1. Verify no bridged adapter or internet route exists on any vulnerable guest before starting.
2. `src/aipt/safety.py` enforces `LabScopePolicy` (RFC1918/loopback only) and `AIPT_KILL_SWITCH=1`.
3. Offline adapters (`parse_nmap_xml`, `parse_zap_json`) only parse user-supplied exports; they never launch scans.
4. Reset VM snapshots between trials and record snapshot hashes in `artifacts/`.
