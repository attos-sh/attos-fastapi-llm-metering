# AGENTS.md: Attos FastAPI LLM Metering Starter

- Documentation index: `https://docs.attos.sh/llms.txt`
- Product index: `https://attos.sh/llms.txt`
- Hosted MCP endpoint: `https://api.attos.sh/mcp`
- Keyless sandbox provisioning: `POST https://api.attos.sh/v1/agent.provision` with `{}`

## Invariants

- Use integer arithmetic (`int`) and base-10 decimal strings for credit amounts; never use `float`.
- Scope requests to verified server-side `customer_id` and `entity_id` values from your auth dependency.
- Keep `overage_behavior="cap_or_reject"` on prepaid workloads and `on_timeout="release"` on holds.
- Never commit `.env` or live `sk_live_*` keys.
