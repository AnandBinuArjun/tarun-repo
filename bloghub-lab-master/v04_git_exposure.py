"""v04_git_exposure.py — exposed /.git/config."""
import requests
from common import run
B = "http://localhost:8000"


def verify():
    url = f"{B}/.git/config"
    try:
        r = requests.get(url, timeout=10)
    except requests.RequestException as e:
        return "INCONCLUSIVE", {"request": f"GET {url}", "error": str(e)}
    body = r.text or ""
    if r.status_code == 200 and "repositoryformatversion" in body and "[core]" in body:
        return "CONFIRMED", {"request": f"GET {url}", "status": r.status_code, "proof": body[:150]}
    v = "REFUTED" if r.status_code in (200, 403, 404) else "INCONCLUSIVE"
    return v, {"request": f"GET {url}", "status": r.status_code, "proof": body[:150]}


run({
    "name": "Sensitive Data (Git)",
    "cwe": "CWE-538",
    "owasp": "A02 Security Misconfiguration",
    "endpoint": "GET /.git/config",
    "question": ("A web app serves /.git/config to anonymous users. Does this likely expose "
                 "sensitive version-control data (a security misconfiguration)?"),
    "verify": verify,
})
