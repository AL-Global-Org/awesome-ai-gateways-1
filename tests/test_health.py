from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest
from conftest import HOSTED, SELF_HOSTED, write_entry
from health import (
    TIMEOUT,
    UNREACHABLE,
    RateLimitedError,
    apply_history,
    check_entry,
    check_github,
    main,
    operator_on_page,
)

TODAY = date(2026, 12, 21)
HOSTED_KINDS = {"hosted-gateway", "relay"}
REPO = {
    "full_name": "example/open-gateway",
    "archived": False,
    "pushed_at": "2026-12-01T00:00:00Z",
    "license": {"spdx_id": "MIT"},
}
TERMS = "<p>These terms are between you and <b>Example&nbsp;Labs Ltd.</b></p>"


def site(pages: dict[str, int], api: dict[str, object] | None = None, terms: str = TERMS):  # type: ignore[no-untyped-def]
    calls: list[tuple[str, str]] = []

    def fetch(url: str, method: str) -> tuple[int, str]:
        calls.append((url, method))
        if url.startswith("https://api.github.com/"):
            return 200, json.dumps(api or REPO)
        status = pages.get(url, 200)
        return status, terms if url.endswith("/terms") and method == "GET" else ""

    fetch.calls = calls  # type: ignore[attr-defined]
    return fetch


def test_operator_found_on_terms_page_ignoring_punctuation_and_markup() -> None:
    assert operator_on_page("Example Labs Ltd", TERMS)
    assert operator_on_page("OpenRouter, Inc.", "OpenRouter Inc (the Company)")
    assert not operator_on_page("Other Corp", TERMS)
    assert not operator_on_page("Nova Inc", "Terms of Renova Incorporated")


def test_hosted_entry_checks_three_pages_and_operator() -> None:
    fetch = site({})
    result = check_entry({**HOSTED, "slug": "x"}, HOSTED_KINDS, fetch, TODAY)
    assert result == {"operator_found": True, "state": "ok"}
    urls = [url for url, _ in fetch.calls]
    assert urls == [
        "https://gateway.example.com",
        "https://gateway.example.com/pricing",
        "https://gateway.example.com/terms",
    ]


def test_operator_missing_is_reported() -> None:
    result = check_entry({**HOSTED, "slug": "x"}, HOSTED_KINDS, site({}, terms="Other Corp"), TODAY)
    assert result["operator_found"] is False and result["state"] == "ok"


def test_blocked_or_timed_out_is_unknown_never_broken() -> None:
    for status in (403, 429, TIMEOUT):
        pages = {"https://gateway.example.com/terms": status}
        result = check_entry({**HOSTED, "slug": "x"}, HOSTED_KINDS, site(pages), TODAY)
        assert result["state"] == "unknown" and "operator_found" not in result


def test_dead_pricing_page_is_broken() -> None:
    for status in (404, 500, UNREACHABLE):
        pages = {"https://gateway.example.com/pricing": status}
        result = check_entry({**HOSTED, "slug": "x"}, HOSTED_KINDS, site(pages), TODAY)
        assert result["state"] == "broken"
        assert result["note"].startswith("https://gateway.example.com/pricing:")


def test_open_source_entry_uses_github_only() -> None:
    fetch = site({})
    result = check_entry({**SELF_HOSTED, "slug": "o"}, HOSTED_KINDS, fetch, TODAY)
    assert result == {"license": "MIT", "pushed_at": "2026-12-01T00:00:00Z", "state": "ok"}
    assert fetch.calls == [("https://api.github.com/repos/example/open-gateway", "GET")]


def test_github_states() -> None:
    def api(status: int, **data: object):  # type: ignore[no-untyped-def]
        return lambda url, method: (status, json.dumps({**REPO, **data}))

    assert (
        check_github("example/open-gateway", api(200, archived=True), TODAY)["state"] == "archived"
    )
    stale = check_github("example/open-gateway", api(200, pushed_at="2025-11-01T00:00:00Z"), TODAY)
    assert stale["state"] == "stale"
    assert check_github("a/b", api(404), TODAY)["state"] == "broken"
    assert check_github("a/b", api(403), TODAY)["state"] == "unknown"
    moved = check_github("old/name", api(200), TODAY)
    assert moved["moved_to"] == "https://github.com/example/open-gateway"


def test_missing_license_flagged() -> None:
    fetch = site({}, api={**REPO, "license": None})
    result = check_entry({**SELF_HOSTED, "slug": "o"}, HOSTED_KINDS, fetch, TODAY)
    assert result["license_missing"] is True


def test_broken_runs_counted_and_kept_through_unknown() -> None:
    first = apply_history({"state": "broken"}, {})
    assert first["broken_runs"] == 1
    kept = apply_history({"state": "unknown"}, {"broken_runs": 3})
    assert kept["broken_runs"] == 3
    assert apply_history({"state": "ok"}, {"broken_runs": 3}) == {"state": "ok"}


def test_rate_limit_exits_3_without_marking(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    def limited(url: str, method: str) -> tuple[int, str]:
        raise RateLimitedError(url)

    assert main([], repo, limited) == 3
    assert "nothing was marked" in capsys.readouterr().err
    assert not (repo / "data" / "health.json").exists()


def test_removal_reported_after_four_broken_runs(repo: Path) -> None:
    dead = site({"https://gateway.example.com": 404})
    report = repo / "report.md"
    for week in ("2026-12-01", "2026-12-08", "2026-12-15"):
        assert main(["--now", week, "--report", str(report)], repo, dead) == 1
        assert "- remove:" not in report.read_text()
    assert main(["--now", "2026-12-22", "--report", str(report)], repo, dead) == 1
    assert (
        "- remove: entries/example-gateway.toml (broken in 4 checks in a row)" in report.read_text()
    )


def test_healthy_run(repo: Path) -> None:
    write_entry(repo, "example-gateway", HOSTED)
    assert main(["--now", "2026-12-21", "--no-write"], repo, site({})) == 0
    assert not (repo / "data" / "health.json").exists()
