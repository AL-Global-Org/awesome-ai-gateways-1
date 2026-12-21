# Gateway, router or relay: what is the difference?

All three put more than one model provider behind one API. They differ in who runs them and who holds the provider keys.

| Kind | Who runs it | Whose provider keys | Example in this list |
| --- | --- | --- | --- |
| `self-hosted-gateway` | You, on your servers | Yours | LiteLLM, Portkey Gateway |
| `hosted-gateway` | A named company | Usually yours, sometimes theirs | Cloudflare AI Gateway |
| `router` | You or a company | Either | vLLM Semantic Router, OpenRouter |
| `relay` | A named company | Theirs: you buy their credit | none yet |

- A **gateway** adds keys, budgets, retries, fallbacks, caching and logs in front of providers.
- A **router** picks the model for each request by cost, quality or rules.
- A **relay** resells model access under its own account and bill.

Hosted entries of any kind must name their operator (the legal entity), a terms page and a pricing page.

`openai_compatible = true` means the service accepts OpenAI-style `POST /chat/completions` requests, the path in OpenAI's published OpenAPI file. It is declared by the submitter, not tested: testing would need paid API keys.
