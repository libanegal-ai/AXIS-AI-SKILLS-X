import unittest
from src.condition import evaluate_condition

def sample():
    return {
        "assessment_id": "demo-001",
        "assessed_at": "2026-12-23T10:00:00Z",
        "battery_context": {"chemistry": "LFP", "application": "stationary_storage"},
        "indicators": [
            {"metric": "SOC", "value": 65, "unit": "%", "method": "bms_estimate", "observed_at": "2026-12-23T09:00:00Z", "source": "synthetic"},
            {"metric": "SOH", "value": 94, "unit": "%", "method": "capacity_test_estimate", "observed_at": "2026-12-23T09:00:00Z", "source": "synthetic"},
            {"metric": "SOP", "value": 12.5, "unit": "kW", "method": "manufacturer_model", "observed_at": "2026-12-23T09:00:00Z", "source": "synthetic"}
        ]
    }

class ConditionTests(unittest.TestCase):
    def test_three_metrics_remain_separate(self):
        out = evaluate_condition(sample())
        self.assertEqual({x["metric"] for x in out["indicators"]}, {"SOC", "SOH", "SOP"})
        self.assertEqual(out["overall_status"], "contextual_indicators_available")

    def test_missing_metric_requires_review(self):
        p = sample(); p["indicators"].pop()
        out = evaluate_condition(p)
        self.assertIn("SOP", out["missing_metrics"])
        self.assertEqual(out["overall_status"], "review_required")

    def test_no_metrics_is_insufficient(self):
        p = sample(); p["indicators"] = []
        self.assertEqual(evaluate_condition(p)["overall_status"], "insufficient_evidence")

    def test_chemistry_required(self):
        p = sample(); p["battery_context"].pop("chemistry")
        with self.assertRaisesRegex(ValueError, "chemistry_and_application_required"): evaluate_condition(p)

    def test_application_required(self):
        p = sample(); p["battery_context"].pop("application")
        with self.assertRaises(ValueError): evaluate_condition(p)

    def test_soc_percentage_range(self):
        p = sample(); p["indicators"][0]["value"] = 101
        with self.assertRaisesRegex(ValueError, "soc_outside"): evaluate_condition(p)

    def test_soh_percentage_range(self):
        p = sample(); p["indicators"][1]["value"] = -1
        with self.assertRaisesRegex(ValueError, "soh_outside"): evaluate_condition(p)

    def test_soc_requires_percent_unit(self):
        p = sample(); p["indicators"][0]["unit"] = "fraction"
        with self.assertRaisesRegex(ValueError, "SOC_unit"): evaluate_condition(p)

    def test_sop_keeps_declared_unit(self):
        out = evaluate_condition(sample())
        sop = next(x for x in out["indicators"] if x["metric"] == "SOP")
        self.assertEqual((sop["value"], sop["unit"]), (12.5, "kW"))

    def test_timezone_required(self):
        p = sample(); p["indicators"][0]["observed_at"] = "2026-12-23T09:00:00"
        with self.assertRaisesRegex(ValueError, "timezone_required"): evaluate_condition(p)

    def test_future_observation_flagged(self):
        p = sample(); p["indicators"][0]["observed_at"] = "2026-12-23T11:00:00Z"
        out = evaluate_condition(p)
        self.assertEqual(out["indicators"][0]["status"], "review_required")

    def test_duplicate_record_flagged(self):
        p = sample(); p["indicators"].append(dict(p["indicators"][0]))
        out = evaluate_condition(p)
        self.assertIn("duplicate_metric_timestamp_source_record", out["indicators"][-1]["review_reasons"])

    def test_unknown_fields_rejected(self):
        p = sample(); p["surprise"] = True
        with self.assertRaisesRegex(ValueError, "unknown_top_level_fields"): evaluate_condition(p)

    def test_unknown_metric_rejected(self):
        p = sample(); p["indicators"][0]["metric"] = "TEMPERATURE"
        with self.assertRaisesRegex(ValueError, "unsupported_metric"): evaluate_condition(p)

    def test_uncertainty_nonnegative(self):
        p = sample(); p["indicators"][0]["uncertainty"] = -0.1
        with self.assertRaisesRegex(ValueError, "uncertainty_must_be_nonnegative"): evaluate_condition(p)

    def test_output_never_claims_verification(self):
        self.assertEqual(evaluate_condition(sample())["verification_state"], "not_verified")

    def test_human_review_always_required(self):
        self.assertTrue(evaluate_condition(sample())["human_review_required"])
