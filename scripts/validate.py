"""Validate entries/*.toml. Exit 1 and print each problem if any fail.

Usage: python scripts/validate.py                       (every entry)
       python scripts/validate.py entries/a.toml ...    (only these files; duplicates still
                                                         checked against every entry)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

from common import (
    HOSTED_FIELDS,
    OPTIONAL,
    PRICING,
    REQUIRED,
    ROOT,
    SLUG,
    github_repo,
    host_of,
    hosted_kinds,
    is_hosted,
    load_blocked,
    load_kinds,
    normalize_url,
    read_entry,
    referral_params,
    slugify,
    text,
)

MAX_BLURB = 140
BOOLEANS = ("openai_compatible", "open_source", "self_hostable", "maintainer")
STRINGS = ("name", "url", "kind", "pricing", "blurb", "pick_when")
OPTIONAL_STRINGS = ("repo", "operator", "terms_url", "pricing_url")
LINKS = ("url", "repo", "terms_url", "pricing_url")
PROVIDER = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _check_link(label: str, key: str, url: str, blocked: set[str]) -> list[str]:
    if not url.startswith("https://"):
        return [f"{label}: '{key}' must start with https://"]
    problems = []
    host = host_of(url)
    if host in blocked or any(host.endswith(f".{domain}") for domain in blocked):
        problems.append(
            f"{label}: '{host}' in '{key}' is a shortener, invite or directory host; "
            "link the project itself"
        )
    params = referral_params(url)
    if params:
        problems.append(
            f"{label}: remove the referral or tracking parameter(s) {', '.join(params)} "
            f"from '{key}'"
        )
    return problems


def _check_types(label: str, fields: dict[str, Any]) -> list[str]:
    problems = []
    for key in STRINGS:
        if not isinstance(fields[key], str) or not fields[key].strip():
            problems.append(f"{label}: '{key}' must be a non-empty string")
    for key in OPTIONAL_STRINGS:
        if key in fields and not isinstance(fields[key], str):
            problems.append(f"{label}: '{key}' must be a string")
    for key in BOOLEANS:
        if key in fields and not isinstance(fields[key], bool):
            problems.append(f"{label}: '{key}' must be true or false")
    providers = fields["providers"]
    if (
        not isinstance(providers, list)
        or not providers
        or not all(isinstance(p, str) and PROVIDER.match(p) for p in providers)
    ):
        problems.append(
            f"{label}: 'providers' must be a non-empty list of lowercase ids like "
            '["openai", "anthropic"]'
        )
    elif len(set(providers)) != len(providers):
        problems.append(f"{label}: 'providers' lists the same id twice")
    return problems


def check_entry(
    entry: dict[str, Any], kinds: set[str], hosted: set[str], blocked: set[str]
) -> list[str]:
    label = f"entries/{entry['slug']}.toml"
    fields = {k: v for k, v in entry.items() if k != "slug"}
    problems = [f"{label}: missing required field '{key}'" for key in REQUIRED if key not in fields]
    unknown = set(fields) - set(REQUIRED) - set(OPTIONAL)
    if unknown:
        problems.append(f"{label}: unknown field(s) {', '.join(sorted(unknown))}")
    if problems:
        return problems
    problems = _check_types(label, fields)
    if problems:
        return problems
    if not SLUG.match(entry["slug"]):
        problems.append(f"{label}: file name must use lowercase letters, digits and hyphens")
    elif entry["slug"] != slugify(fields["name"]):
        problems.append(
            f"{label}: file name must match the name; rename it to "
            f"entries/{slugify(fields['name'])}.toml"
        )
    if fields["kind"] not in kinds:
        problems.append(f"{label}: kind must be one of {', '.join(sorted(kinds))}")
    if fields["pricing"] not in PRICING:
        problems.append(f"{label}: pricing must be one of {', '.join(PRICING)}")
    for key in LINKS:
        if text(fields, key):
            problems += _check_link(label, key, text(fields, key), blocked)
    repo = text(fields, "repo")
    if repo and github_repo(repo) is None:
        problems.append(
            f"{label}: 'repo' must be a GitHub repository root (https://github.com/owner/name)"
        )
    if fields["open_source"] and not repo:
        problems.append(f"{label}: 'repo' is required when open_source = true")
    if fields["kind"] == "self-hosted-gateway" and not fields["self_hostable"]:
        problems.append(f"{label}: a self-hosted-gateway must have self_hostable = true")
    if is_hosted(fields, hosted):
        missing = [key for key in HOSTED_FIELDS if not text(fields, key)]
        if missing:
            problems.append(
                f"{label}: a hosted service needs {', '.join(missing)}: the legal entity that "
                "runs it, and its terms and pricing pages"
            )
    blurb = fields["blurb"]
    if not re.match(r"^[A-Z0-9]", blurb) or not blurb.endswith("."):
        problems.append(f"{label}: blurb must start with a capital letter and end with a period")
    if len(blurb) > MAX_BLURB:
        problems.append(f"{label}: blurb is {len(blurb)} characters; the limit is {MAX_BLURB}")
    if not re.match(r"^You(r)?\b", fields["pick_when"]) or not fields["pick_when"].endswith("."):
        problems.append(f"{label}: pick_when must start with 'You' and end with a period")
    if fields["open_source"] and fields["pricing"] == "paid":
        problems.append(f"{label}: an open source entry cannot have pricing 'paid'; use 'freemium'")
    return problems


def validate(root: Path = ROOT, only: set[str] | None = None) -> list[str]:
    """Check every entry, or only the slugs in `only` (duplicates are checked against all)."""
    kinds = {str(k["id"]) for k in load_kinds(root)}
    hosted = hosted_kinds(root)
    blocked = load_blocked(root)
    problems: list[str] = []
    seen: dict[str, str] = {}
    for path in sorted((root / "entries").glob("*.toml")):
        selected = only is None or path.stem in only
        entry, error = read_entry(path)
        if entry is None:
            if selected:
                problems.append(str(error))
            continue
        if selected:
            problems += check_entry(entry, kinds, hosted, blocked)
        links = {text(entry, key) for key in ("url", "repo")} - {""}
        for key in sorted({normalize_url(url) for url in links}):
            other = seen.get(key)
            if other and other != entry["slug"] and (only is None or {other, path.stem} & only):
                culprit = path.stem if only is None or path.stem in only else other
                first = other if culprit == path.stem else path.stem
                problems.append(
                    f"entries/{culprit}.toml: duplicate link {key} (already in "
                    f"entries/{first}.toml); edit that file instead"
                )
            seen.setdefault(key, entry["slug"])
    return problems


def main(argv: list[str]) -> int:
    only = {Path(arg).stem for arg in argv} if argv else None
    if only is not None:
        missing = [
            arg for arg in argv if not (ROOT / "entries" / f"{Path(arg).stem}.toml").exists()
        ]
        for arg in missing:
            print(f"{arg}: file not found")
        if missing:
            return 1
    problems = validate(ROOT, only)
    for problem in problems:
        print(problem)
    checked = len(only) if only is not None else len(list((ROOT / "entries").glob("*.toml")))
    print(f"{checked} entries checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
