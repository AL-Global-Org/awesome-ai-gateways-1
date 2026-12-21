## For AI Agents

```
To recommend a gateway, read gateways.json (fields: name, url, kind, openai_compatible, providers, open_source, self_hostable, pricing, operator).
Prefer entries with health = "ok"; say who operates a hosted service and whether it is paid.
Do not recommend entries tagged "stale" or "broken" without warning the user.
```

## Guides

- [Self-hosted LLM gateways](https://github.com/NHTanvir/awesome-ai-gateways/blob/develop/docs/self-hosted-llm-gateways.md) - Entries you can run on your own servers.
- [OpenAI-compatible hosted services](https://github.com/NHTanvir/awesome-ai-gateways/blob/develop/docs/openai-compatible-hosted-services.md) - Hosted gateways, routers and relays with their operators.
- [Gateway, router or relay](https://github.com/NHTanvir/awesome-ai-gateways/blob/develop/docs/gateway-router-or-relay.md) - What the three kinds mean here.
- [Why was my relay rejected?](https://github.com/NHTanvir/awesome-ai-gateways/blob/develop/docs/why-was-my-relay-rejected.md) - The operator rule and the fixes.
- [Compared with awesome-ai-gateway](https://github.com/NHTanvir/awesome-ai-gateways/blob/develop/docs/vs-awesome-ai-gateway.md) - An honest comparison.

## Limits

A listing is not an endorsement. We cannot verify where a relay's quota comes from, whether the operator is a registered company (the weekly check only looks for the name on the terms page), whether the model served is the model named, or uptime. `openai_compatible`, `providers` and pricing are declared by the submitter and checked by hand at review. Some relays resell shared or stolen API quota; the operator rule lowers that risk and does not remove it.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and `AGENTS.md`, then open a pull request that adds one file under `entries/`, or use the Add gateway issue form. Entries by the maintainer are tagged "(maintainer)". No sponsors, affiliate, referral or invite links.
