from __future__ import annotations

import subprocess
from pathlib import Path

from conftest import hosted, write_entry
from pr_check import check_pr, code_changed, main

NEW = hosted(
    name="New Relay",
    url="https://relay.example.net",
    kind="relay",
    terms_url="https://relay.example.net/terms",
    pricing_url="https://relay.example.net/pricing",
)


def test_valid_one_file_pr_passes(repo: Path) -> None:
    write_entry(repo, "new-relay", NEW)
    assert check_pr([("A", "entries/new-relay.toml")], repo) == []


def test_pr_touching_generated_file_fails(repo: Path) -> None:
    write_entry(repo, "new-relay", NEW)
    for path in (
        "README.md",
        "gateways.json",
        "data/health.json",
        "docs/gateway-router-or-relay.md",
    ):
        problems = check_pr([("A", "entries/new-relay.toml"), ("M", path)], repo)
        assert problems == [
            f"{path} is generated after merge; revert your change to it and add or edit only "
            "entries/<slug>.toml"
        ]


def test_entry_pr_changes_nothing_else(repo: Path) -> None:
    problems = check_pr([("A", "entries/example-gateway.toml"), ("M", "scripts/validate.py")], repo)
    assert problems == [
        "an entry PR changes one file under entries/ and nothing else; also changed: "
        "scripts/validate.py"
    ]


def test_one_entry_per_pr(repo: Path) -> None:
    problems = check_pr(
        [("A", "entries/example-gateway.toml"), ("A", "entries/open-gateway.toml")], repo
    )
    assert len(problems) == 1 and problems[0].startswith("one entry per PR")


def test_hosted_rule_enforced_on_pr(repo: Path) -> None:
    write_entry(repo, "new-relay", {k: v for k, v in NEW.items() if k != "operator"})
    assert "needs operator" in check_pr([("A", "entries/new-relay.toml")], repo)[0]


def test_code_changed() -> None:
    assert code_changed([("M", "pyproject.toml")]) and code_changed([("M", "data/kinds.toml")])
    assert not code_changed([("A", "entries/x.toml")])


def _commit(repo: Path, message: str) -> None:
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", message],
        cwd=repo,
        check=True,
    )


def test_main_against_git_base(repo: Path, tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=repo, check=True)
    _commit(repo, "base")
    subprocess.run(["git", "checkout", "-qb", "pr"], cwd=repo, check=True)
    write_entry(repo, "new-relay", NEW)
    _commit(repo, "add relay")
    assert main(["--base", "develop"], repo) == 0
    (repo / "gateways.json").write_text("[]\n")
    _commit(repo, "edit generated")
    assert main(["--base", "develop"], repo) == 1
    out = tmp_path / "gh-output"
    assert main(["--base", "develop", "--code-only", str(out)], repo) == 0
    assert out.read_text() == "code=false\n"
