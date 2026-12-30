# Attos FastAPI LLM Metering Starter

**Attos** ([https://attos.sh](https://attos.sh)) is a usage-based billing API for AI and infrastructure products: meter tokens, reserve credits atomically before a job starts, and settle exact charges with `10^9` integer precision.

This starter demonstrates B2B pooled team credits with per-seat attribution, atomic `run_outcome` holds, and daily spending limits in FastAPI using `attos-sdk`.

- Product: [https://attos.sh](https://attos.sh)
- Docs: [https://docs.attos.sh](https://docs.attos.sh)
- Agent Index: [https://attos.sh/llms.txt](https://attos.sh/llms.txt)

## 1. Provision a keyless sandbox

```sh
curl -sX POST https://api.attos.sh/v1/agent.provision \
  -H "Content-Type: application/json" -d '{}'
```

Push the included `b2b-seats-pooled` catalog:

```sh
attos push --config catalog.json --gateway-url https://api.attos.sh --apply
```

## 2. Endpoints

- `POST /v1/generate`: reserves workspace credits for `seat_id`, runs the model call, and settles exact token usage via `override_value`.
- `GET /v1/seats/{seat_id}/usage`: queries usage filtered by customer and seat entity ID.
- `POST /v1/controls`: configures daily `usage_limits` via `set_billing_controls`.

For 3-line LLM and agent step holds (`v0.2.0`), use `meter_llm_call` / `metered_agent_step` from `attos.ai`.

## 3. Run unit tests

```sh
python3 -m unittest discover -s tests -v
```

## License

MIT (Discrete Instruments LLC).
