---
trigger: model_decision
description: "Attos FastAPI pooled credit and LLM metering conventions"
---

# Attos FastAPI Metering Rules

- Docs index: `https://docs.attos.sh/llms.txt` | Keyless sandbox: `POST https://api.attos.sh/v1/agent.provision`
- Use `meter_llm_call` / `metered_agent_step` from `attos.ai` for atomic holds with exact integer `10^9` quanta math.
- Never use `float` for credit or billing arithmetic; pass validated base-10 decimal strings.
- Derive `customer_id` and `entity_id` from verified server auth; keep `ATTOS_API_KEY` server-side only.
- Omit admin-only `models` from tenant `catalog.json`.
