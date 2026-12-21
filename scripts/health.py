"""Check every entry and write data/health.json.

Usage: python scripts/health.py [--no-write] [--report PATH] [--now YYYY-MM-DD]
Exit codes: 0 nothing to report, 1 something to report, 3 rate limited (nothing written).
Open-source entries: GitHub API (exists, archived, last push, license).
Hosted entries: HTTP status of url, terms_url and pricing_url, and the operator name on the
terms page. Blocked or timed out -> unknown, never broken. Set GITHUB_TOKEN for the API limit.
"""

from __future__ import annotations

import html
import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from common import ROOT, github_repo, hosted_kinds, is_hosted, load_entries, load_health, text

STALE_AFTER = timedelta(days=365)
REMOVE_AFTER = 4
MAX_BODY = 3_000_000
REFUSED = (401, 403, 429)
TIMEOUT = -1
UNREACHABLE = 0
SEVERITY = ("ok", "unknown", "stale", "archived", "broken")
Fetch = Callable[[str, str], tuple[int, str]]


class RateLimitedError(Exception):
    """The GitHub API refused; no verdict can be given."""


def http_fetch(url: str, method: str) -> tuple[int, str]:
    """HTTP status and body text (GET only). TIMEOUT or UNREACHABLE instead of raising."""
    is_api = url.startswith("https://api.github.com/")
    headers = {"User-Agent": "Mozilla/5.0 (awesome-ai-gateways health check)"}
    if is_api:
        headers["Accept"] = "application/vnd.github+json"
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            body = response.read(MAX_BODY) if method == "GET" else b""
            return response.status, body.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        remaining = exc.headers.get("X-RateLimit-Remaining")
        if is_api and (exc.code == 429 or (exc.code == 403 and remaining == "0")):
            raise RateLimitedError(url) from exc
        return exc.code, ""
    except TimeoutError:
        return TIMEOUT, ""
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            return TIMEOUT, ""
        return UNREACHABLE, ""
    except (http.client.HTTPException, OSError):
        # Raised while reading the response, for example when the server closes the connection.
        return UNREACHABLE, ""


def _describe(status: int) -> str:
    if status == TIMEOUT:
        return "timed out"
    if status == UNREACHABLE:
        return "could not connect"
    return f"HTTP {status}"


def _plain(value: str) -> str:
    """Lowercase, entities decoded, tags dropped, punctuation and spacing folded."""
    value = re.sub(r"<[^>]+>", " ", html.unescape(value))
    return " ".join(re.sub(r"[., ]", " ", value).lower().split())


def operator_on_page(operator: str, page: str) -> bool:
    """Whole words only: "Nova Inc" is not on a page that says "Renova Incorporated"."""
    return re.search(rf"(?<!\w){re.escape(_plain(operator))}(?!\w)", _plain(page)) is not None


def check_github(repo: str, fetch: Fetch, today: date) -> dict[str, Any]:
    status, body = fetch(f"https://api.github.com/repos/{repo}", "GET")
    if status in REFUSED or status == TIMEOUT:
        return {"state": "unknown", "notes": [f"GitHub API {_describe(status)}"]}
    if status != 200:
        return {"state": "broken", "notes": [f"repository {_describe(status)}"]}
    data = json.loads(body)
    license_info = data.get("license") or {}
    result: dict[str, Any] = {
        "license": license_info.get("spdx_id"),
        "pushed_at": data.get("pushed_at"),
        "notes": [],
    }
    canonical = str(data.get("full_name", repo))
    if canonical.lower() != repo.lower():
        result["moved_to"] = f"https://github.com/{canonical}"
    if data.get("archived"):
        return {**result, "state": "archived", "notes": ["repository is archived"]}
    pushed = datetime.fromisoformat(str(data["pushed_at"]).replace("Z", "+00:00")).date()
    if today - pushed > STALE_AFTER:
        return {**result, "state": "stale", "notes": [f"no push since {pushed}"]}
    return {**result, "state": "ok"}


def check_page(url: str, fetch: Fetch, need_body: bool = False) -> tuple[str, str, str]:
    """(state, note, body) for one page."""
    status, body = fetch(url, "GET" if need_body else "HEAD")
    if not need_body and (
        status in (*REFUSED, 404, 405, 501, TIMEOUT, UNREACHABLE) or status >= 500
    ):
        status, body = fetch(url, "GET")
    if 200 <= status < 400:
        return "ok", "", body
    if status in REFUSED or status == TIMEOUT:
        return "unknown", f"{url}: {_describe(status)}, no verdict", ""
    return "broken", f"{url}: {_describe(status)}", ""


def _worst(states: list[str]) -> str:
    return max(states, key=SEVERITY.index)


def check_entry(
    entry: dict[str, Any], hosted: set[str], fetch: Fetch, today: date
) -> dict[str, Any]:
    repo = github_repo(text(entry, "repo"))
    result: dict[str, Any] = check_github(repo, fetch, today) if repo else {"notes": []}
    states = [result.pop("state")] if repo else []
    notes: list[str] = result.pop("notes")
    pages = [text(entry, "url")]
    if is_hosted(entry, hosted):
        pages += [text(entry, "pricing_url")]
    elif repo:
        pages = []
    for page in dict.fromkeys(p for p in pages if p):
        state, note, _ = check_page(page, fetch)
        states.append(state)
        notes += [note] if note else []
    terms = text(entry, "terms_url")
    if is_hosted(entry, hosted) and terms:
        state, note, body = check_page(terms, fetch, need_body=True)
        states.append(state)
        notes += [note] if note else []
        if state == "ok":
            result["operator_found"] = operator_on_page(text(entry, "operator"), body)
    if entry["open_source"] and repo and "license" in result and result["license"] is None:
        result["license_missing"] = True
    result["state"] = _worst(states or ["unknown"])
    if notes:
        result["note"] = "; ".join(notes)
    return result


def apply_history(result: dict[str, Any], previous: dict[str, Any]) -> dict[str, Any]:
    """Count broken runs in a row; a no-verdict run keeps the count."""
    runs = int(previous.get("broken_runs", 0))
    if result["state"] == "broken":
        return {**result, "broken_runs": runs + 1}
    if result["state"] == "unknown" and runs:
        return {**result, "broken_runs": runs}
    return result


def check_all(
    entries: list[dict[str, Any]],
    hosted: set[str],
    fetch: Fetch,
    today: date,
    previous: dict[str, Any],
) -> dict[str, Any]:
    old = previous.get("entries", {})
    results = {
        e["slug"]: apply_history(check_entry(e, hosted, fetch, today), old.get(e["slug"], {}))
        for e in entries
    }
    return {"checked": today.isoformat(), "entries": dict(sorted(results.items()))}


def report(health: dict[str, Any]) -> str:
    lines = []
    for slug, info in health["entries"].items():
        name = f"entries/{slug}.toml"
        if info["state"] in ("broken", "archived", "stale"):
            lines.append(f"- {info['state']}: {name} ({info.get('note', '')})")
        if info.get("broken_runs", 0) >= REMOVE_AFTER:
            lines.append(f"- remove: {name} (broken in {info['broken_runs']} checks in a row)")
        if info.get("operator_found") is False:
            lines.append(f"- operator not found on the terms page: {name}")
        if info.get("license_missing"):
            lines.append(f"- no license detected by GitHub: {name} (open_source = true)")
        if info.get("moved_to"):
            lines.append(f'- moved: {name}, set repo = "{info["moved_to"]}"')
    if not lines:
        return f"All entries are healthy (checked {health['checked']}).\n"
    return "\n".join([f"Health check, {health['checked']}:", "", *lines]) + "\n"


def main(argv: list[str], root: Path = ROOT, fetch: Fetch = http_fetch) -> int:
    today = (
        date.fromisoformat(argv[argv.index("--now") + 1])
        if "--now" in argv
        else datetime.now(UTC).date()
    )
    try:
        health = check_all(load_entries(root), hosted_kinds(root), fetch, today, load_health(root))
    except RateLimitedError as exc:
        print(f"rate limited ({exc}); nothing was marked", file=sys.stderr)
        return 3
    text_report = report(health)
    print(text_report, end="")
    if "--report" in argv:
        Path(argv[argv.index("--report") + 1]).write_text(text_report, encoding="utf-8")
    if "--no-write" not in argv:
        path = root / "data" / "health.json"
        path.write_text(json.dumps(health, indent=2) + "\n", encoding="utf-8")
    return 0 if text_report.startswith("All entries are healthy") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
