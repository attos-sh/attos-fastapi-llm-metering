from __future__ import annotations

import json
import pathlib
import sys
import types
import unittest
from unittest.mock import patch

from app.billing import meter_seat_generation, tokens_to_credits

ROOT = pathlib.Path(__file__).resolve().parent.parent


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def run_outcome(self, fn, **kwargs):
        result = fn(object())
        self.calls.append({"kwargs": kwargs, "result": result})
        return types.SimpleNamespace(value=result.value, finalization={"reason": "confirmed"})


class BillingTests(unittest.TestCase):
    def test_tokens_to_credits_exact(self) -> None:
        self.assertEqual(tokens_to_credits(1000, 500), "2.500")
        self.assertEqual(tokens_to_credits(1, 0), "0.001")
        self.assertEqual(tokens_to_credits(0, 1), "0.003")
        with self.assertRaises(ValueError):
            tokens_to_credits(-1, 0)
        bool_input: int = True
        with self.assertRaises(ValueError):
            tokens_to_credits(bool_input, 0)

    def test_meter_seat_generation_passes_entity_and_override(self) -> None:
        fake_attos = types.ModuleType("attos")

        class OutcomeResult:
            def __init__(self, *, value, billable, override_value):
                self.value = value
                self.billable = billable
                self.override_value = override_value

        setattr(fake_attos, "OutcomeResult", OutcomeResult)
        with patch.dict(sys.modules, {"attos": fake_attos}):
            client = FakeClient()
            receipt = meter_seat_generation(
                client,
                customer_id="cust_demo_b2b",
                seat_id="seat_alice",
                job_id="job_1",
                max_credits="20",
                run_fn=lambda: {"text": "ok", "input_tokens": 1000, "output_tokens": 500},
            )
            self.assertEqual(receipt.finalization["reason"], "confirmed")
            self.assertEqual(client.calls[0]["kwargs"]["entity_id"], "seat_alice")
            self.assertEqual(client.calls[0]["kwargs"]["feature_id"], "workspace_credits")
            self.assertEqual(client.calls[0]["kwargs"]["overage_behavior"], "cap_or_reject")
            self.assertEqual(client.calls[0]["result"].override_value, "2.500")

    def test_catalog_has_pooled_credits_and_no_models(self) -> None:
        catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
        self.assertNotIn("models", catalog)
        business_items = [p for p in catalog["plans"] if p["id"] == "business"][0]["items"]
        wc = [item for item in business_items if item["feature_id"] == "workspace_credits"][0]
        self.assertTrue(wc["pooled"])


if __name__ == "__main__":
    unittest.main()
