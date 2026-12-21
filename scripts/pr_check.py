"""Check what a pull request changes: generated files are off limits, entries are validated.

Usage: python scripts/pr_check.py --base origin/develop   (check the PR, exit 1 on problems)
       python scripts/pr_check.py --base origin/develop --code-only FILE
       (append code=true|false to FILE, the GitHub step output, and exit 0)
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from common import ROOT, SLUG, is_generated
from validate import validate

CODE_PATHS = ("scripts/", "tests/", ".github/", "data/", "pyproject.toml", "uv.lock")


def changed_files(base: str, root: Path = ROOT) -> list[tuple[str, str]]:
    """(status letter, path) for each file the PR changes compared with the merge base."""
    out = subprocess.run(
        ["git", "diff", "--name-status", "--no-renames", "-z", f"{base}...HEAD"],
        cwd=root,
        check=True,
        capture_output=True,
        encoding="utf-8",
    ).stdout
    fields = out.split("\0")[:-1]
    return [(status[0], path) for status, path in zip(fields[::2], fields[1::2], strict=True)]


def is_entry(path: str) -> bool:
    return path.startswith("entries/") and path.endswith(".toml") and path.count("/") == 1


def is_misplaced(path: str) -> bool:
    """A file under entries/ that is not entries/<slug>.toml, so it would never be rendered."""
    return path.startswith("entries/") and not (is_entry(path) and SLUG.match(Path(path).stem))


def code_changed(changes: list[tuple[str, str]]) -> bool:
    return any(path.startswith(CODE_PATHS) for _, path in changes)


def check_pr(changes: list[tuple[str, str]], root: Path = ROOT) -> list[str]:
    problems = []
    for status, path in changes:
        if status != "D" and is_misplaced(path):
            problems.append(
                f"{path} is not a valid entry file; name it entries/<slug>.toml, with only "
                "lowercase letters, digits and hyphens in the slug"
            )
        if is_generated(path):
            problems.append(
                f"{path} is generated after merge; revert your change to it and add or edit "
                "only entries/<slug>.toml"
            )
    entries = [(status, path) for status, path in changes if is_entry(path)]
    if entries:
        others = [p for _, p in changes if not is_entry(p) and not is_generated(p)]
        if others:
            problems.append(
                "an entry PR changes one file under entries/ and nothing else; also changed: "
                + ", ".join(others)
            )
        if len(entries) > 1:
            problems.append(
                f"one entry per PR; this PR changes {len(entries)} entry files: "
                + ", ".join(p for _, p in entries)
            )
    added = {Path(p).stem for status, p in entries if status != "D"}
    if added:
        problems += validate(root, added)
    return problems


def main(argv: list[str], root: Path = ROOT) -> int:
    base = argv[argv.index("--base") + 1] if "--base" in argv else "origin/develop"
    changes = changed_files(base, root)
    if "--code-only" in argv:
        with open(argv[argv.index("--code-only") + 1], "a", encoding="utf-8") as out:
            out.write(f"code={'true' if code_changed(changes) else 'false'}\n")
        return 0
    problems = check_pr(changes, root)
    prefix = "::error::" if os.environ.get("GITHUB_ACTIONS") == "true" else ""
    for problem in problems:
        print(f"{prefix}{problem}")
    print(f"{len(changes)} changed files, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
