import unittest

from src.predictive import analyse_series


def obs(oid, day, value, source=None):
    return {
        "observation_id": oid,
        "timestamp": f"2026-12-{day:02d}T00:00:00Z",
        "value": value,
        "source_reference": source or f"synthetic://obs/{oid}",
        "quality_status": "checked",
    }


def payload(observations=None, **extra):
    result = {
        "request_id": "fnd006-test",
        "entity_id": "synthetic-asset",
        "metric": "synthetic-index",
        "forecast_steps": 2,
        "declared_use": "informational",
        "observations": observations if observations is not None else [
            obs("o1", 1, 10), obs("o2", 2, 12), obs("o3", 3, 14)
        ],
    }
    result.update(extra)
    return result


class FND006Tests(unittest.TestCase):
    def test_linear_series_projection(self):
        result = analyse_series(payload())
        self.assertTrue(result["forecast_available"])
        self.assertAlmostEqual(result["diagnostics"]["slope_per_observation"], 2.0)
        self.assertAlmostEqual(result["forecast"][0]["value"], 16.0)

    def test_fewer_than_three_observations_no_forecast(self):
        result = analyse_series(payload([obs("o1", 1, 10), obs("o2", 2, 12)]))
        self.assertEqual(result["status"], "insufficient_data")
        self.assertFalse(result["forecast_available"])
        self.assertEqual(result["forecast"], [])

    def test_safety_critical_use_blocks_forecast(self):
        result = analyse_series(payload(declared_use="safety_critical"))
        self.assertEqual(result["status"], "blocked")
        self.assertFalse(result["forecast_available"])
        self.assertTrue(result["human_review_required"])

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            analyse_series(payload([obs("same", 1, 1), obs("same", 2, 2), obs("third", 3, 3)]))

    def test_duplicate_timestamps_rejected(self):
        rows = [obs("o1", 1, 1), obs("o2", 1, 2), obs("o3", 2, 3)]
        with self.assertRaises(ValueError):
            analyse_series(payload(rows))

    def test_non_finite_values_rejected(self):
        rows = [obs("o1", 1, 1), obs("o2", 2, float("nan")), obs("o3", 3, 3)]
        with self.assertRaises(ValueError):
            analyse_series(payload(rows))

    def test_timezone_is_required(self):
        rows = [obs("o1", 1, 1), obs("o2", 2, 2), obs("o3", 3, 3)]
        rows[0]["timestamp"] = "2026-12-01T00:00:00"
        with self.assertRaises(ValueError):
            analyse_series(payload(rows))

    def test_provenance_survives_sorting(self):
        rows = [obs("later", 3, 3), obs("earlier", 1, 1), obs("middle", 2, 2)]
        result = analyse_series(payload(rows))
        self.assertEqual([r["observation_id"] for r in result["observations"]], ["earlier", "middle", "later"])
        self.assertEqual(result["observations"][0]["source_reference"], "synthetic://obs/earlier")
        self.assertAlmostEqual(result["diagnostics"]["slope_per_observation"], 1.0)

    def test_mae_not_described_as_prediction_interval(self):
        result = analyse_series(payload())
        self.assertIn("No calibrated prediction interval is provided", result["uncertainty_statement"])

    def test_forecast_steps_bounds(self):
        with self.assertRaises(ValueError):
            analyse_series(payload(forecast_steps=25))

    def test_deterministic_output(self):
        p = payload()
        self.assertEqual(analyse_series(p), analyse_series(p))

    def test_forecast_is_explicitly_unvalidated(self):
        result = analyse_series(payload())
        self.assertEqual(result["model_status"], "exploratory_unvalidated_ols_baseline")
        self.assertTrue(result["human_review_required"])


if __name__ == "__main__":
    unittest.main()
