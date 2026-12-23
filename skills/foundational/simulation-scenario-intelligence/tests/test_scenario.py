import unittest

from src.scenario import compare_scenarios


def scenario(sid="s1", multiplier=1, delta=0, assumptions=None):
    return {
        "scenario_id": sid, "label": f"Scenario {sid}",
        "multiplier": multiplier, "additive_delta": delta,
        "assumptions": assumptions if assumptions is not None else ["synthetic assumption"],
    }


def payload(scenarios=None, **extra):
    result = {
        "request_id": "fnd007-test", "metric": "synthetic_metric",
        "unit": "synthetic_units", "baseline_value": 100,
        "declared_use": "informational",
        "scenarios": scenarios if scenarios is not None else [scenario()],
    }
    result.update(extra)
    return result


class FND007Tests(unittest.TestCase):
    def test_formula_applied(self):
        result = compare_scenarios(payload([scenario(multiplier=0.9, delta=5)]))
        self.assertAlmostEqual(result["results"][0]["scenario_value"], 95)

    def test_identity_scenario_matches_baseline(self):
        result = compare_scenarios(payload([scenario(multiplier=1, delta=0)]))
        self.assertEqual(result["results"][0]["scenario_value"], 100)

    def test_absolute_and_percentage_difference(self):
        result = compare_scenarios(payload([scenario(multiplier=0.9, delta=0)]))
        self.assertEqual(result["results"][0]["absolute_difference"], -10)
        self.assertEqual(result["results"][0]["percentage_difference"], -10)

    def test_zero_baseline_percentage_is_null(self):
        result = compare_scenarios(payload([scenario(multiplier=2, delta=3)], baseline_value=0))
        self.assertIsNone(result["results"][0]["percentage_difference"])

    def test_safety_critical_is_blocked(self):
        result = compare_scenarios(payload(declared_use="safety_critical"))
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["results"], [])
        self.assertTrue(result["human_review_required"])

    def test_duplicate_scenario_ids_rejected(self):
        with self.assertRaises(ValueError):
            compare_scenarios(payload([scenario("same"), scenario("same")]))

    def test_negative_multiplier_rejected(self):
        with self.assertRaises(ValueError):
            compare_scenarios(payload([scenario(multiplier=-1)]))

    def test_non_finite_baseline_rejected(self):
        with self.assertRaises(ValueError):
            compare_scenarios(payload(baseline_value=float("nan")))

    def test_scenario_limit_enforced(self):
        with self.assertRaises(ValueError):
            compare_scenarios(payload([scenario(f"s{i}") for i in range(51)]))

    def test_assumptions_preserved(self):
        assumptions = ["hypothesis A", "hypothesis B"]
        result = compare_scenarios(payload([scenario(assumptions=assumptions)]))
        self.assertEqual(result["results"][0]["assumptions"], assumptions)

    def test_deterministic_output(self):
        p = payload([scenario("b", 1.1, 0), scenario("a", 0.9, 2)])
        self.assertEqual(compare_scenarios(p), compare_scenarios(p))

    def test_zero_multiplier_returns_delta(self):
        result = compare_scenarios(payload([scenario(multiplier=0, delta=7)]))
        self.assertEqual(result["results"][0]["scenario_value"], 7)

    def test_arithmetic_overflow_is_rejected(self):
        with self.assertRaises(ValueError):
            compare_scenarios(payload([scenario(multiplier=1e308)], baseline_value=1e308))


if __name__ == "__main__":
    unittest.main()
