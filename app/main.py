from __future__ import annotations

import os
import time
from functools import lru_cache
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.billing import meter_seat_generation

app = FastAPI(title="Attos FastAPI LLM Metering Starter")


@lru_cache(maxsize=1)
def get_client() -> Any:
    from attos import AttosClient

    return AttosClient(
        os.environ.get("ATTOS_GATEWAY_URL", "https://api.attos.sh"),
        api_key=os.environ["ATTOS_API_KEY"],
    )


class GenerateRequest(BaseModel):
    customer_id: str
    seat_id: str
    job_id: str
    prompt: str
    max_credits: str = "20"


class ControlsRequest(BaseModel):
    customer_id: str
    daily_limit: str


@app.post("/v1/generate")
def generate(req: GenerateRequest) -> dict[str, Any]:
    from attos import AttosApiError, OutcomeDeniedError

    client = get_client()

    def run_model() -> dict[str, Any]:
        # Replace with your OpenAI / Anthropic / local inference call.
        return {
            "text": f"Echo: {req.prompt}",
            "input_tokens": 1000,
            "output_tokens": 500,
        }

    try:
        receipt = meter_seat_generation(
            client,
            customer_id=req.customer_id,
            seat_id=req.seat_id,
            job_id=req.job_id,
            max_credits=req.max_credits,
            run_fn=run_model,
        )
    except OutcomeDeniedError as err:
        raise HTTPException(status_code=402, detail="insufficient_credits") from err
    except AttosApiError as err:
        if err.status == 402:
            raise HTTPException(status_code=402, detail="insufficient_credits") from err
        raise

    return {
        "result": receipt.value,
        "finalization": receipt.finalization,
    }


@app.get("/v1/seats/{seat_id}/usage")
def seat_usage(
    customer_id: str,
    seat_id: str,
    from_ms: int | None = None,
    to_ms: int | None = None,
) -> Any:
    client = get_client()
    resolved_to = to_ms if to_ms is not None else int(time.time() * 1000)
    resolved_from = from_ms if from_ms is not None else resolved_to - 86_400_000
    return client.query_usage(
        {
            "customer_id": customer_id,
            "entity_id": seat_id,
            "feature_id": "workspace_credits",
            "from_ms": resolved_from,
            "to_ms": resolved_to,
        }
    )


@app.post("/v1/controls")
def set_controls(req: ControlsRequest) -> Any:
    client = get_client()
    return client.set_billing_controls(
        {
            "customer_id": req.customer_id,
            "usage_limits": [
                {
                    "feature_id": "workspace_credits",
                    "enabled": True,
                    "limit": req.daily_limit,
                    "interval": "day",
                }
            ],
        }
    )
