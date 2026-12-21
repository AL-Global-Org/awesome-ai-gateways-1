# Why was my relay rejected?

Hosted gateways, routers and relays are listed only when they name who runs them. Check these first.

| Reason | Fix |
| --- | --- |
| No `operator`, `terms_url` or `pricing_url` | Add the legal entity that runs the service and links to its terms and public pricing pages. |
| The operator name is not on the terms page | Use the exact name the terms page uses, such as "Example Labs Ltd". |
| Referral, invite or affiliate link (`?aff=`, `?ref=`, `?invite=`) | Use the plain URL. |
| Shortener, Telegram or Discord link as `url` | Link the service's own website. |
| Several brand names from one operator | Keep one entry per operator and service. |
| Blurb copied from another list | Write one sentence in your own words. |
| Edited README.md or gateways.json | Revert them; they are generated after the merge. |
| Duplicate URL | Update the existing entry file instead. |

There is no "unverified relays" section. Entries that stay broken in 4 weekly checks in a row are removed.
