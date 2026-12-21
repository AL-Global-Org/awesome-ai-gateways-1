from __future__ import annotations

import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

HOSTED: dict[str, object] = {
    "name": "Example Gateway",
    "url": "https://gateway.example.com",
    "kind": "hosted-gateway",
    "openai_compatible": True,
    "providers": ["openai", "anthropic"],
    "open_source": False,
    "self_hostable": False,
    "pricing": "paid",
    "operator": "Example Labs Ltd",
    "terms_url": "https://gateway.example.com/terms",
    "pricing_url": "https://gateway.example.com/pricing",
    "blurb": "Routes requests to several model providers behind one key.",
    "pick_when": "You want one bill and no server to run.",
    "maintainer": False,
}

SELF_HOSTED: dict[str, object] = {
    "name": "Open Gateway",
    "url": "https://open.example.org",
    "repo": "https://github.com/example/open-gateway",
    "kind": "self-hosted-gateway",
    "openai_compatible": True,
    "providers": ["openai", "ollama"],
    "open_source": True,
    "self_hostable": True,
    "pricing": "free",
    "blurb": "Runs a multi-provider proxy on your own servers.",
    "pick_when": "You want to keep keys and logs in house.",
}


def _value(value: object) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, list):
        return "[" + ", ".join(_value(v) for v in value) + "]"
    if isinstance(value, int):
        return str(value)
    escaped = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def toml_for(entry: dict[str, object]) -> str:
    return "".join(f"{key} = {_value(value)}\n" for key, value in entry.items())


def hosted(**overrides: object) -> dict[str, object]:
    return {**HOSTED, **overrides}


def self_hosted(**overrides: object) -> dict[str, object]:
    return {**SELF_HOSTED, **overrides}


def write_entry(repo: Path, slug: str, data: dict[str, object]) -> Path:
    path = repo / "entries" / f"{slug}.toml"
    path.write_text(toml_for(data), encoding="utf-8")
    return path


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "data", tmp_path / "data", ignore=shutil.ignore_patterns("health.json"))
    (tmp_path / "entries").mkdir()
    write_entry(tmp_path, "example-gateway", HOSTED)
    write_entry(tmp_path, "open-gateway", SELF_HOSTED)
    return tmp_path
