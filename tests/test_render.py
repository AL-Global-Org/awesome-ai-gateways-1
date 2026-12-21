from __future__ import annotations

import json
from pathlib import Path

from common import ROOT
from conftest import HOSTED, SELF_HOSTED, hosted, write_entry
from render import item, main, outputs

HOSTED_E = {**HOSTED, "slug": "example-gateway"}
OPEN_E = {**SELF_HOSTED, "slug": "open-gateway"}


def test_render_is_deterministic(repo: Path) -> None:
    assert outputs(repo) == outputs(repo)


def test_real_data_renders_sections_in_kind_order() -> None:
    readme = outputs(ROOT)[ROOT / "README.md"]
    order = [
        readme.index(f"## {t}") for t in ("Self-Hosted Gateways", "Hosted Gateways", "Routers")
    ]
    assert order == sorted(order)
    assert "## API Relays" not in readme


def test_hosted_item_names_operator() -> None:
    assert item(HOSTED_E, {}) == (
        "- [Example Gateway](https://gateway.example.com) - Routes requests to several model "
        "providers behind one key. Pick it when you want one bill and no server to run. "
        "closed source, OpenAI-compatible, paid, operated by Example Labs Ltd."
    )


def test_operator_ending_in_a_period_is_not_doubled() -> None:
    line = item({**HOSTED_E, "operator": "Example Labs, Inc."}, {})
    assert line.endswith("operated by Example Labs, Inc.")
    assert not line.endswith("..")


def test_open_item_shows_license_and_health_flags() -> None:
    health = {"entries": {"open-gateway": {"state": "stale", "license": "MIT"}}}
    assert item(OPEN_E, health).endswith("MIT, self-hostable, OpenAI-compatible, free, stale.")
    assert item({**OPEN_E, "maintainer": True}, {}).endswith("free, (maintainer).")


def test_gateways_json(repo: Path) -> None:
    data = json.loads(outputs(repo)[repo / "gateways.json"])
    assert data["count"] == 2
    first = data["gateways"][0]
    assert first["name"] == "Example Gateway" and first["repo"] is None
    assert first["operator"] == "Example Labs Ltd" and first["providers"] == ["openai", "anthropic"]
    assert data["gateways"][1]["operator"] is None and data["gateways"][1]["health"] == "unchecked"


def test_docs_pages(repo: Path) -> None:
    write_entry(
        repo,
        "relay-two",
        hosted(name="Relay Two", url="https://r2.example", kind="relay", openai_compatible=False),
    )
    files = outputs(repo)
    self_page = files[repo / "docs" / "self-hosted-llm-gateways.md"]
    assert "[Open Gateway]" in self_page and "[Example Gateway]" not in self_page
    compat = files[repo / "docs" / "openai-compatible-hosted-services.md"]
    assert "[Example Gateway]" in compat and "[Relay Two]" not in compat
    assert "Do not edit by hand" in files[repo / "docs" / "why-was-my-relay-rejected.md"]


def test_check_flag(repo: Path) -> None:
    assert main([], repo) == 0 and main(["--check"], repo) == 0
    write_entry(repo, "open-gateway", {**SELF_HOSTED, "pricing": "freemium"})
    assert main(["--check"], repo) == 1
