"""Shared loading and URL helpers for validate.py, pr_check.py, render.py and health.py."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlparse

ROOT = Path(__file__).resolve().parent.parent
PRICING = ("free", "freemium", "paid")
REQUIRED = (
    "name",
    "url",
    "kind",
    "openai_compatible",
    "providers",
    "open_source",
    "self_hostable",
    "pricing",
    "blurb",
    "pick_when",
)
OPTIONAL = ("repo", "operator", "terms_url", "pricing_url", "maintainer")
HOSTED_FIELDS = ("operator", "terms_url", "pricing_url")
GENERATED = ("README.md", "gateways.json", "data/health.json")
GENERATED_DIRS = ("docs/",)
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
GITHUB_REPO = re.compile(r"^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$")
REFERRAL_PARAMS = (
    "ref",
    "aff",
    "affiliate",
    "via",
    "referral",
    "referrer",
    "invite",
    "invite_code",
    "inviter",
    "promo",
    "fbclid",
    "gclid",
)


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def normalize_url(url: str) -> str:
    """Key used to spot duplicates: no scheme, www, query, fragment, trailing slash or .git."""
    parsed = urlparse(url.strip())
    host = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/").removesuffix(".git").rstrip("/")
    return f"{host}{path}".lower()


def host_of(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")


def referral_params(url: str) -> list[str]:
    """Referral and tracking keys in the query, or after the # as in /#/register?aff=x."""
    parsed = urlparse(url)
    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    pairs += parse_qsl(parsed.fragment.rpartition("?")[2])
    keys = [key.lower() for key, _ in pairs]
    return [k for k in keys if k.startswith("utm_") or k in REFERRAL_PARAMS]


def github_repo(url: str) -> str | None:
    match = GITHUB_REPO.match(url)
    return f"{match.group(1)}/{match.group(2)}" if match else None


def is_generated(path: str) -> bool:
    return path in GENERATED or path.startswith(GENERATED_DIRS)


def text(entry: dict[str, Any], key: str) -> str:
    """An optional string field; missing and "" both mean not set."""
    value = entry.get(key, "")
    return value.strip() if isinstance(value, str) else ""


def is_hosted(entry: dict[str, Any], hosted_kinds: set[str]) -> bool:
    return entry.get("kind") in hosted_kinds or entry.get("self_hostable") is False


def read_entry(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        return None, f"{path.name}: not valid TOML ({exc})"
    except UnicodeDecodeError:
        return None, f"{path.name}: not UTF-8 text"
    return {**data, "slug": path.stem}, None


def load_entries(root: Path = ROOT) -> list[dict[str, Any]]:
    entries = []
    for path in sorted((root / "entries").glob("*.toml")):
        entry, error = read_entry(path)
        if entry is None:
            raise ValueError(error)
        entries.append(entry)
    return entries


def load_kinds(root: Path = ROOT) -> list[dict[str, Any]]:
    data = tomllib.loads((root / "data" / "kinds.toml").read_text(encoding="utf-8"))
    return list(data["kind"])


def hosted_kinds(root: Path = ROOT) -> set[str]:
    return {str(k["id"]) for k in load_kinds(root) if k.get("hosted")}


def load_blocked(root: Path = ROOT) -> set[str]:
    lines = (root / "data" / "blocked_domains.txt").read_text(encoding="utf-8").splitlines()
    return {line.strip().lower() for line in lines if line.strip() and not line.startswith("#")}


def load_health(root: Path = ROOT) -> dict[str, Any]:
    path = root / "data" / "health.json"
    if not path.exists():
        return {"checked": None, "entries": {}}
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data
