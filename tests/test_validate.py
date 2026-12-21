from __future__ import annotations

from pathlib import Path

import pytest
from common import normalize_url, referral_params, slugify
from conftest import HOSTED, ROOT, hosted, self_hosted, write_entry
from validate import main, validate

H = "entries/example-gateway.toml"


def test_seed_entries_are_valid() -> None:
    assert validate(ROOT) == []


def test_fixture_entries_pass(repo: Path) -> None:
    assert validate(repo) == []


@pytest.mark.parametrize("key", ["name", "url", "kind", "openai_compatible", "providers"])
def test_missing_required_field_fails(repo: Path, key: str) -> None:
    write_entry(repo, "example-gateway", {k: v for k, v in HOSTED.items() if k != key})
    assert validate(repo) == [f"{H}: missing required field '{key}'"]


def test_unknown_field_and_types(repo: Path) -> None:
    write_entry(repo, "example-gateway", hosted(stars=5))
    assert validate(repo) == [f"{H}: unknown field(s) stars"]
    write_entry(repo, "example-gateway", hosted(openai_compatible="yes"))
    assert validate(repo) == [f"{H}: 'openai_compatible' must be true or false"]


def test_providers_must_be_lowercase_ids(repo: Path) -> None:
    for bad in ([], ["OpenAI"], ["open ai"], "openai"):
        write_entry(repo, "example-gateway", hosted(providers=bad))
        assert "'providers' must be a non-empty list" in validate(repo)[0], bad
    write_entry(repo, "example-gateway", hosted(providers=["openai", "openai"]))
    assert validate(repo) == [f"{H}: 'providers' lists the same id twice"]


def test_duplicate_url_after_normalization_fails(repo: Path) -> None:
    for i, url in enumerate(
        [
            "https://GATEWAY.example.com/",
            "https://www.gateway.example.com",
            "https://gateway.example.com/#about",
        ],
        start=1,
    ):
        write_entry(repo, f"copy-{i}", hosted(name=f"Copy {i}", url=url))
    problems = validate(repo)
    assert len(problems) == 3 and all("duplicate link gateway.example.com" in p for p in problems)


def test_duplicate_repo_reported_on_changed_file(repo: Path) -> None:
    write_entry(
        repo,
        "fork",
        self_hosted(
            name="Fork",
            url="https://fork.example",
            repo="https://github.com/Example/Open-Gateway.git",
        ),
    )
    assert validate(repo, {"fork"}) == [
        "entries/fork.toml: duplicate link github.com/example/open-gateway (already in "
        "entries/open-gateway.toml); edit that file instead"
    ]


@pytest.mark.parametrize(
    "query", ["aff=123", "ref=abc", "invite=x", "utm_source=list", "invite_code=9"]
)
def test_referral_query_rejected(repo: Path, query: str) -> None:
    write_entry(repo, "example-gateway", hosted(url=f"https://gateway.example.com/?{query}"))
    problems = validate(repo)
    assert len(problems) == 1 and "remove the referral or tracking parameter" in problems[0]
    write_entry(
        repo, "example-gateway", hosted(pricing_url=f"https://gateway.example.com/pricing?{query}")
    )
    assert "from 'pricing_url'" in validate(repo)[0]


def test_blocked_hosts(repo: Path) -> None:
    write_entry(repo, "example-gateway", hosted(url="https://t.me/examplerelay"))
    assert "'t.me' in 'url' is a shortener, invite or directory host" in validate(repo)[0]


@pytest.mark.parametrize("missing", ["operator", "terms_url", "pricing_url"])
def test_hosted_entry_needs_operator_terms_pricing(repo: Path, missing: str) -> None:
    write_entry(repo, "example-gateway", {k: v for k, v in HOSTED.items() if k != missing})
    assert validate(repo) == [
        f"{H}: a hosted service needs {missing}: the legal entity that runs it, and its terms "
        "and pricing pages"
    ]
    write_entry(repo, "example-gateway", hosted(**{missing: ""}))
    assert f"needs {missing}" in validate(repo)[0]


def test_relay_and_hosted_router_also_need_operator(repo: Path) -> None:
    bare = {k: v for k, v in HOSTED.items() if k not in ("operator", "terms_url", "pricing_url")}
    write_entry(repo, "example-gateway", {**bare, "kind": "relay", "self_hostable": True})
    assert "needs operator, terms_url, pricing_url" in validate(repo)[0]
    write_entry(repo, "example-gateway", {**bare, "kind": "router"})
    assert "needs operator, terms_url, pricing_url" in validate(repo)[0]
    write_entry(repo, "example-gateway", {**bare, "kind": "router", "self_hostable": True})
    assert validate(repo) == []


def test_open_source_needs_repo_and_self_hosted_kind_consistency(repo: Path) -> None:
    write_entry(repo, "open-gateway", self_hosted(repo=""))
    assert validate(repo) == [
        "entries/open-gateway.toml: 'repo' is required when open_source = true"
    ]
    write_entry(
        repo,
        "open-gateway",
        self_hosted(
            self_hostable=False,
            operator="X Inc",
            terms_url="https://open.example.org/t",
            pricing_url="https://open.example.org/p",
        ),
    )
    assert validate(repo) == [
        "entries/open-gateway.toml: a self-hosted-gateway must have self_hostable = true"
    ]
    write_entry(repo, "open-gateway", self_hosted(repo="https://gitlab.com/a/b"))
    assert "GitHub repository root" in validate(repo)[0]


def test_slug_and_text_rules(repo: Path) -> None:
    write_entry(repo, "gateway", hosted())
    assert any("rename it to entries/example-gateway.toml" in p for p in validate(repo))
    write_entry(repo, "example-gateway", hosted(blurb="x" * 150))
    problems = " | ".join(validate(repo, {"example-gateway"}))
    assert "capital letter" in problems and "151 characters" not in problems
    assert "150 characters" in problems
    write_entry(repo, "example-gateway", hosted(pick_when="Pick it for bills."))
    assert "must start with 'You'" in validate(repo, {"example-gateway"})[0]


def test_enums_and_paid_open_source(repo: Path) -> None:
    write_entry(repo, "example-gateway", hosted(kind="proxy", pricing="cheap"))
    problems = " | ".join(validate(repo))
    assert "kind must be one of hosted-gateway, relay, router, self-hosted-gateway" in problems
    assert "pricing must be one of free, freemium, paid" in problems
    write_entry(repo, "example-gateway", hosted())
    write_entry(repo, "open-gateway", self_hosted(pricing="paid"))
    assert validate(repo) == [
        "entries/open-gateway.toml: an open source entry cannot have pricing 'paid'; use 'freemium'"
    ]


def test_bad_toml_reported(repo: Path) -> None:
    (repo / "entries" / "bad.toml").write_text("name = \n", encoding="utf-8")
    assert validate(repo, {"bad"})[0].startswith("bad.toml: not valid TOML")


def test_helpers() -> None:
    assert slugify("Cloudflare AI Gateway") == "cloudflare-ai-gateway"
    assert normalize_url("https://www.X.com/a.git") == "x.com/a"
    assert referral_params("https://x.com/?page=2&AFF=1") == ["aff"]


def test_main_missing_file(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["entries/nope.toml"]) == 1
    assert "file not found" in capsys.readouterr().out


def test_referral_after_hash_is_found() -> None:
    assert referral_params("https://relay.example/#/register?aff=AbC1") == ["aff"]
    assert referral_params("https://relay.example/#aff=AbC1") == ["aff"]
    assert referral_params("https://relay.example/docs#ref") == []
