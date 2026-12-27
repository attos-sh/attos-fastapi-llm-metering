from __future__ import annotations

from collections.abc import Callable
from typing import Any


def tokens_to_credits(input_tokens: int, output_tokens: int) -> str:
    """Convert token counts to exact base-10 credit strings (no floats).

    Uses 0.001 credits per input token and 0.003 credits per output token.
    """
    if isinstance(input_tokens, bool) or not isinstance(input_tokens, int) or input_tokens < 0:
        raise ValueError("input_tokens must be a non-negative integer")
    if isinstance(output_tokens, bool) or not isinstance(output_tokens, int) or output_tokens < 0:
        raise ValueError("output_tokens must be a non-negative integer")

    milli = input_tokens + 3 * output_tokens
    return f"{milli // 1000}.{milli % 1000:03d}"


def meter_seat_generation(
    client: Any,
    *,
    customer_id: str,
    seat_id: str,
    job_id: str,
    max_credits: str,
    run_fn: Callable[[], dict[str, Any]],
) -> Any:
    """Reserve workspace credits scoped to a seat entity, then settle actual usage."""
    from attos import OutcomeResult

    def execute(_ctx: Any) -> OutcomeResult:
        output = run_fn()
        actual = tokens_to_credits(output["input_tokens"], output["output_tokens"])
        return OutcomeResult(value=output, billable=True, override_value=actual)

    return client.run_outcome(
        execute,
        customer_id=customer_id,
        entity_id=seat_id,
        feature_id="workspace_credits",
        lock_key=f"seat_job:{job_id}",
        required=max_credits,
        ttl_ms=60_000,
        on_timeout="release",
        overage_behavior="cap_or_reject",
    )
