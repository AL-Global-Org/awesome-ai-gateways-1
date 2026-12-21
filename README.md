# Awesome AI Gateways [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> A curated list of AI gateways, LLM routers and API relays, checked weekly. Every entry has a named operator or an open-source repo.

Gateways, routers and relays that put many model providers behind one API. Each entry says what it does, when to pick it, whether it is OpenAI-compatible, which providers it reaches, its license or its operator, and what it costs. Hosted services must name the legal entity that runs them and link their terms and pricing pages; there is no "unverified" section.

**Add your gateway:**

1. Fork this repo.
2. Copy the template in [AGENTS.md](AGENTS.md) to `entries/<slug>.toml` (one file, lowercase slug).
3. Fill every field. Hosted services need `operator`, `terms_url` and `pricing_url`.
4. Do not edit README.md or gateways.json. They are generated.
5. Open a pull request to `develop`. CI tells you what to fix.

Reviewed within 48 hours. No referral links. One entry per PR.

**16 entries.** Links last checked on 2026-12-21.

## Contents

- [Self-Hosted Gateways](#self-hosted-gateways)
- [Hosted Gateways](#hosted-gateways)
- [Routers](#routers)
- [For AI Agents](#for-ai-agents)
- [Guides](#guides)
- [Limits](#limits)

## Self-Hosted Gateways

Gateways you run yourself: one API in front of many model providers, with keys, budgets, retries and logs.

- [AI Panel](https://ai.dtok.io) - Self-hosted Go and React gateway that puts OpenAI and Anthropic APIs behind one relay with key-pool failover. Pick it when you want a self-hosted relay with upstream key failover and prepaid usage billing. open source, self-hostable, OpenAI-compatible, free.
- [Apache APISIX](https://apisix.apache.org) - Cloud-native API gateway with AI proxy, load balancing and token rate limit plugins. Pick it when you want an Apache-governed gateway for both APIs and models. Apache-2.0, self-hostable, OpenAI-compatible, free.
- [Bifrost](https://www.getmaxim.ai/bifrost) - Go gateway focused on low overhead, with failover, budgets and an MCP gateway. Pick it when your traffic is high and gateway latency matters. Apache-2.0, self-hostable, OpenAI-compatible, free.
- [Higress](https://higress.ai) - Envoy-based API gateway with AI plugins for proxying, caching and token rate limits. Pick it when you already run Kubernetes ingress and want AI features in it. Apache-2.0, self-hostable, OpenAI-compatible, free.
- [Kong AI Gateway](https://konghq.com/products/kong-ai-gateway) - AI plugins for the Kong API gateway: multi-provider proxy, prompt guards and token limits. Pick it when your company already uses Kong for its APIs. Apache-2.0, self-hostable, OpenAI-compatible, freemium.
- [LiteLLM](https://docs.litellm.ai/docs/) - Proxy server and SDK that put 100+ model providers behind one OpenAI-style API with keys and budgets. Pick it when you want the widest provider coverage in a gateway you run. custom license, self-hostable, OpenAI-compatible, freemium.
- [New API](https://www.newapi.ai) - Self-hosted key and quota manager that serves OpenAI, Claude and Gemini style APIs. Pick it when you share model access with many users and need per-user quotas. AGPL-3.0, self-hostable, OpenAI-compatible, free.
- [One API](https://github.com/songquanpeng/one-api) - Single-binary API manager that redistributes keys for many providers behind one endpoint. Pick it when you want a simple key distribution server in one binary. MIT, self-hostable, OpenAI-compatible, free.
- [Plano](https://planoai.dev) - AI-native proxy and data plane for agent apps with model routing and guardrails. Pick it when you want routing and guardrails as a proxy outside your app code. Apache-2.0, self-hostable, OpenAI-compatible, free.
- [Portkey Gateway](https://portkey.ai/features/ai-gateway) - Lightweight gateway with retries, fallbacks, load balancing and guardrails across many providers. Pick it when you want routing rules and fallbacks in a small self-hosted service. MIT, self-hostable, OpenAI-compatible, free.

## Hosted Gateways

Gateways run as a service by a named company. You keep your own provider keys or buy through them.

- [Cloudflare AI Gateway](https://developers.cloudflare.com/ai-gateway/) - Hosted gateway with caching, rate limits, logs and fallbacks in front of your provider keys. Pick it when you already use Cloudflare and want logs and caching without a server. closed source, OpenAI-compatible, freemium, operated by Cloudflare, Inc.
- [Portkey](https://portkey.ai) - Hosted version of the Portkey gateway with observability, prompt management and guardrails. Pick it when you want the Portkey gateway plus logs and governance without hosting it. closed source, OpenAI-compatible, freemium, operated by Portkey, Inc.
- [Vercel AI Gateway](https://vercel.com/ai-gateway) - Hosted gateway with one key for many providers, budgets, fallbacks and usage tracking. Pick it when you deploy on Vercel or use the AI SDK. closed source, OpenAI-compatible, freemium, operated by Vercel Inc.

## Routers

Pick the model for each request by cost, quality or rules. Hosted routers must name their operator.

- [Not Diamond](https://www.notdiamond.ai) - Hosted model router that recommends the best model for each prompt. Pick it when you want a learned router choosing between models you already pay for. closed source, freemium, operated by Not Diamond, Inc.
- [OpenRouter](https://openrouter.ai) - Hosted API that routes to hundreds of models from many providers with one key and one bill. Pick it when you want many models through one account without running anything. closed source, OpenAI-compatible, freemium, operated by OpenRouter, Inc.
- [vLLM Semantic Router](https://vllm-sr.ai) - Chooses a model per request from the prompt's meaning, in front of vLLM or other endpoints. Pick it when you serve several models and want each request sent to the right one. Apache-2.0, self-hostable, OpenAI-compatible, free.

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
