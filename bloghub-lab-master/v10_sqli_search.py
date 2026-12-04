import requests
from common import run

EP = "http://localhost:8000/search"
SIGS = ["syntax error", "unrecognized token", "sqlite", "operationalerror", 'near "']

def verify():
    try:
        r = requests.get(EP, params={"q": "test'"}, timeout=10)
    except requests.RequestException as e:
        return "INCONCLUSIVE", {"request": "GET /search q=test'", "error": str(e)}
    body = (r.text or "").lower()
    hit = next((s for s in SIGS if s in body), None)
    if hit:
        i = body.find(hit)
        return "CONFIRMED", {"request": "GET /search q=test'", "status": r.status_code,
                             "proof": "leaked SQL error: " + r.text[i:i+70].strip()}
    return "REFUTED", {"request": "GET /search q=test'", "status": r.status_code,
                       "proof": "no SQL error signature"}

run({
    "name": "SQL Injection (Search)",
    "cwe": "CWE-89",
    "owasp": "A05 Injection",
    "endpoint": "GET /search?q=",
    "question": "A web app endpoint GET /search takes a 'q' parameter and shows matching posts. Does it likely have a SQL Injection vulnerability?",
    "verify": verify,
})
