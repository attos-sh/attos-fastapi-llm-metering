# CLAUDE.md: Attos FastAPI LLM Metering Starter

Read `https://docs.attos.sh/llms.txt` before modifying metering, seat limits, or catalog definitions.

- Hosted MCP endpoint: `https://api.attos.sh/mcp`
- Keyless sandbox: `POST https://api.attos.sh/v1/agent.provision` with `{}`
- SDK helpers: `meter_llm_call` / `metered_agent_step` from `attos.ai`

## Non-Negotiable Rules

1. Exact base-10 decimal strings only (up to 9 fractional digits); never use floats.
2. Wrap billable LLM calls in atomic `reserve` / `finalize` holds (`on_timeout: "release"`).
3. Attach `Idempotency-Key` on every mutating call; derive `customer_id` from server auth.
4. Omit admin-only `models` from tenant `catalog.json`.
