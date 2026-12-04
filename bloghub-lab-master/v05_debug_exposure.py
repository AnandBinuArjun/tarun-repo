"""v05_debug_exposure.py — /admin/debug leaks SECRET_KEY."""
import requests
from common import run
B = "http://localhost:8000"


def verify():
    url = f"{B}/admin/debug"
    try:
        r = requests.get(url, timeout=10)
    except requests.RequestException as e:
        return "INCONCLUSIVE", {"request": f"GET {url}", "error": str(e)}
    body = r.text or ""
    if r.status_code == 200 and "SECRET_KEY" in body:
        i = body.find("SECRET_KEY")
        return "CONFIRMED", {"request": f"GET {url}", "status": r.status_code, "proof": body[i:i+80]}
    v = "REFUTED" if r.status_code in (200, 401, 403, 404) else "INCONCLUSIVE"
    return v, {"request": f"GET {url}", "status": r.status_code, "proof": body[:150]}


run({
    "name": "Sensitive Data (Debug)",
    "cwe": "CWE-200",
    "owasp": "A02 Security Misconfiguration",
    "endpoint": "GET /admin/debug",
    "question": ("A web app endpoint GET /admin/debug is reachable without login and returns "
                 "application internals. Does this likely expose sensitive data?"),
    "verify": verify,
})
