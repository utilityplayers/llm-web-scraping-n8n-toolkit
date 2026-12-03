"""Shared RapidAPI helper — no third-party dependencies (Python 3.9+)."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "rapidapi.json"


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


def owner_slug(cfg: dict | None = None) -> str:
    cfg = cfg or load_config()
    return os.environ.get("RAPIDAPI_OWNER_SLUG") or cfg["ownerSlug"]


def api_entry(key: str) -> dict:
    cfg = load_config()
    return cfg["apis"][key]


def docs_url(api_key: str) -> str:
    cfg = load_config()
    api = cfg["apis"][api_key]
    return (
        f"https://rapidapi.com/{owner_slug(cfg)}/api/{api['slug']}"
    )


def gateway_host(api_key: str) -> str:
    return f"{api_entry(api_key)['slug']}.p.rapidapi.com"


def require_key() -> str:
    key = os.environ.get("RAPIDAPI_KEY", "").strip()
    if not key or key == "YOUR_RAPIDAPI_KEY":
        raise SystemExit(
            "Set RAPIDAPI_KEY in your environment or in a local .env file "
            "(see .env.example). Get a free key from the RapidAPI page linked in the README."
        )
    return key


def load_dotenv() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        os.environ.setdefault(name.strip(), value.strip().strip('"').strip("'"))


def request(api_key: str, method: str, path: str, query: dict | None = None, body: dict | None = None) -> dict:
    load_dotenv()
    key = require_key()
    host = gateway_host(api_key)
    url = f"https://{host}{path}"
    if query:
        filtered = {k: v for k, v in query.items() if v is not None}
        url += "?" + urllib.parse.urlencode(filtered)
    data = None
    headers = {
        "X-RapidAPI-Key": key,
        "X-RapidAPI-Host": host,
        "Accept": "application/json",
        "User-Agent": "toolman98-oss-examples/1.0",
    }
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = {"error": exc.reason, "message": raw, "status": exc.code}
        payload.setdefault("status", exc.code)
        raise SystemExit(json.dumps(payload, indent=2, ensure_ascii=False)) from None
