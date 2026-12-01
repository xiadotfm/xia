"""xAI for XIA: one thin helper for every call she makes to api.x.ai.

  python "mind/xai.py" models          which models this key can use
  python "mind/xai.py" voices          the voices text to speech offers
  python "mind/xai.py" spent           what this project has used so far, from its own log

The key is read from .env (XAI_API_KEY) and is never printed or written anywhere else.
Every call is logged to gen/xai log.jsonl with its token and tool counts, so her running cost is always known.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.x.ai/v1"
LOG = ROOT / "gen" / "xai log.jsonl"
BRAIN = "grok-4.7"                      # the newest text model on 2026-12-01 (docs.grok.com)


def key():
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("XAI_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("no XAI_API_KEY in .env")


def call(method, path, body=None, raw=False, timeout=180):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json", "User-Agent": "xia/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
            return r.status, (data if raw else json.loads(data))
    except urllib.error.HTTPError as e:
        data = e.read()
        try:
            return e.code, json.loads(data)
        except Exception:
            return e.code, {"error": data[:400].decode("utf-8", "replace")}


def log(entry):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    entry["at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "models"
    if what == "models":
        st, d = call("GET", "/models")
        if st != 200:
            print("refused:", st, str(d)[:300])
        else:
            ids = sorted(m.get("id", "") for m in d.get("data", []))
            print(len(ids), "models:", ", ".join(ids))
    elif what == "voices":
        st, d = call("GET", "/tts/voices")
        print(st, json.dumps(d)[:2500])
    elif what == "spent":
        rows = [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines()] if LOG.exists() else []
        print(len(rows), "calls logged;", sum(r.get("usd", 0) or 0 for r in rows), "USD by my own count")
