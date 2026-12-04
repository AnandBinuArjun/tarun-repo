"""
common.py  —  shared engine for the per-vulnerability experiments.
AI finds (ask each model RUNS times, with retries + warm-up) -> verifier proves
it -> save reports/<vuln>.json. Models never decide truth; the oracle does.
"""
import json
import re
import time
from pathlib import Path

from openai import OpenAI

MODELS = ["qwen2.5:7b", "llama3.1:8b", "mistral:7b"]
RUNS = 5
RETRIES = 3
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama", timeout=180)


def _verdict(ans: str) -> str:
    for w in re.findall(r"[A-Za-z]+", ans.upper()):
        if w in ("YES", "NO"):
            return w
    return "UNPARSED"


def _one_call(model: str, question: str) -> str:
    last = ""
    for attempt in range(RETRIES):
        try:
            r = client.chat.completions.create(
                model=model, temperature=0, max_tokens=8,
                messages=[{"role": "user",
                           "content": question + " Respond with exactly one word: YES or NO."}],
            )
            return (r.choices[0].message.content or "").strip()
        except Exception as e:
            last = f"ERROR: {e}"
            time.sleep(3 * (attempt + 1))
    return last


def ask_models(question: str):
    rates, raw, errs = {}, {}, {}
    for m in MODELS:
        _one_call(m, "Say READY.")
        yes = err = 0
        answers = []
        for _ in range(RUNS):
            a = _one_call(m, question)
            answers.append(a)
            if a.startswith("ERROR"):
                err += 1
            elif _verdict(a) == "YES":
                yes += 1
        rates[m], errs[m], raw[m] = f"{yes}/{RUNS}", err, answers
        print(f"  {m:14} {rates[m]}" + (f"   ({err} errors)" if err else ""))
        time.sleep(2)
    return rates, raw, errs


def run(vuln: dict):
    print(f"=== {vuln['name']}  ({vuln['cwe']}) ===")
    verdict, evidence = vuln["verify"]()
    print(f"verifier: {verdict}")
    rates, raw, errs = ask_models(vuln["question"])
    report = {
        "name": vuln["name"], "cwe": vuln["cwe"], "owasp": vuln["owasp"],
        "endpoint": vuln["endpoint"],
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "verifier_verdict": verdict,
        "evidence": evidence,
        "model_results": rates,
        "model_errors": errs,
        "model_raw_answers": raw,
    }
    Path("reports").mkdir(exist_ok=True)
    safe = (vuln["name"].replace(" ", "_").replace("(", "").replace(")", "")
            .replace("/", "_"))
    out = Path("reports") / f"{safe}.json"
    out.write_text(json.dumps(report, indent=2))
    print(f"saved -> {out}\n")
    return report
