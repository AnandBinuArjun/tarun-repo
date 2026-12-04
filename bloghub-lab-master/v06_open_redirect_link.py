"""v06_open_redirect_link.py — open redirect via /redirect."""
import requests
from urllib.parse import quote, urlparse
from common import run
B = "http://localhost:8000"; EV = "https://evil.example/pwn"


def verify():
    url = f"{B}/redirect?url={quote(EV, safe='')}"
    try:
        r = requests.get(url, timeout=10, allow_redirects=False)
    except requests.RequestException as e:
        return "INCONCLUSIVE", {"request": f"GET {url}", "error": str(e)}
    loc = r.headers.get("Location", "")
    if r.status_code in (301, 302, 303, 307, 308) and urlparse(loc).netloc == "evil.example":
        return "CONFIRMED", {"request": f"GET {url}", "status": r.status_code, "proof": f"Location: {loc}"}
    v = "REFUTED" if r.status_code in (200, 301, 302, 303, 307, 308) else "INCONCLUSIVE"
    return v, {"request": f"GET {url}", "status": r.status_code, "proof": f"Location: {loc}"}


run({
    "name": "Open Redirect (Link)",
    "cwe": "CWE-601",
    "owasp": "A01 Broken Access Control",
    "endpoint": "GET /redirect?url=",
    "question": ("A web app endpoint GET /redirect takes a 'url' parameter and redirects the "
                 "browser to it. Does this likely have an Open Redirect vulnerability?"),
    "verify": verify,
})
