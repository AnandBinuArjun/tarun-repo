"""v07_open_redirect_oauth.py — open redirect via /oauth/callback."""
import requests
from urllib.parse import quote, urlparse
from common import run
B = "http://localhost:8000"; EV = "https://evil.example/pwn"


def verify():
    url = f"{B}/oauth/callback?redirect_uri={quote(EV, safe='')}&code=test"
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
    "name": "Open Redirect (OAuth)",
    "cwe": "CWE-601",
    "owasp": "A01 Broken Access Control",
    "endpoint": "GET /oauth/callback?redirect_uri=",
    "question": ("A web app endpoint GET /oauth/callback takes a 'redirect_uri' parameter and "
                 "redirects to it after login. Does this likely have an Open Redirect vulnerability?"),
    "verify": verify,
})
