# Contributing

The steps and the template are in [AGENTS.md](AGENTS.md). This page is the selection policy.

## Selection criteria

- The entry puts more than one model provider behind one API: a gateway, a router or a relay.
- Hosted services name a legal entity as `operator`, and link a terms page and a public pricing page. The operator name must appear on the terms page.
- Open-source entries link a GitHub repository.
- Links go to the project's own site or repository. No shorteners, Telegram or Discord links, affiliate, referral or invite links.
- The blurb and `pick_when` are in your own words.
- One entry per operator and service; several brand names from one operator are rejected.

## Review

- Every PR goes to `develop`. A correct one-file PR passes `pr.yml`; review target is 48 hours.
- The maintainer opens the URL, terms and pricing pages by hand before merging, and merges with a merge commit, never squash.
- After merge, `render.yml` rebuilds `README.md`, `gateways.json` and `docs/`.
- A weekly job checks repos (exists, archived, last push, license) and hosted pages (url, terms, pricing, operator on the terms page). Results go to one "Health" issue. Blocked or timed-out checks are `unknown`, never `broken`. Entries `broken` in 4 weekly checks in a row are removed.

## Maintainer setup (once)

```sh
gh api -X PUT repos/NHTanvir/awesome-ai-gateways/actions/permissions/fork-pr-contributor-approval \
  -f approval_policy=first_time_contributors_new_to_github
```

Merge only when `pr.yml` is green. Do not make it a required check, because `render.yml` pushes generated files straight to `develop`.

## Development

```sh
uv sync
uv run ruff check . && uv run mypy && uv run pytest
uv run python scripts/validate.py
uv run python scripts/render.py
```
