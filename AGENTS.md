# Submitting an entry (for AI agents and people)

1. Fork the repo and branch from `develop`.
2. Copy the template below to `entries/<slug>.toml`. The slug is the name in lowercase with hyphens: "Example Gateway" -> `entries/example-gateway.toml`.
3. Fill every field from the project's own pages.
4. Change no other file.
5. Open a PR to `develop` and tick the PR template checklist. If `pr.yml` fails, read the message, fix the file and push again. No fork? Use the "Add gateway" issue form.

## Template

```toml
name = ""
url = ""                     # https, no referral or tracking parameters
repo = ""                    # https://github.com/owner/name; required when open_source = true
kind = ""                    # self-hosted-gateway | hosted-gateway | router | relay
openai_compatible = false    # declared: serves POST /chat/completions
providers = []               # lowercase ids, e.g. ["openai", "anthropic"]
open_source = false
self_hostable = false
pricing = ""                 # free | freemium | paid
# the next three are required for hosted-gateway, relay and anything with self_hostable = false
operator = ""                # the legal entity, as written on the terms page
terms_url = ""
pricing_url = ""
blurb = ""                   # one sentence, capital letter, period, at most 140 characters
pick_when = ""               # starts with "You", ends with a period
maintainer = false           # true only if the maintainer of this list makes it
```

## What CI checks

- Only one file under `entries/` changed, and no generated file (`README.md`, `gateways.json`, `data/health.json`, `docs/`).
- Required keys and types; `kind` and `pricing` values; the file name equals the slug of `name`.
- `https` links; no referral or tracking parameters (`?aff=`, `?ref=`, `?invite=`, `utm_*`); no blocked hosts (`data/blocked_domains.txt`).
- Hosted services have `operator`, `terms_url` and `pricing_url`; open-source entries have `repo`.
- No duplicate `url` or `repo` after normalization (case, `www.`, trailing slash, `.git`).

## Common rejections

- README or `gateways.json` edited -> revert them; they are generated after the merge.
- Hosted relay without operator, terms or pricing -> add the legal entity and both URLs, or the PR is closed.
- Referral or invite link -> use the plain URL.
- Duplicate URL -> update the existing file instead.
