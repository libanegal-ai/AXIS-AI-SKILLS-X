import unittest
from copy import deepcopy

from src.quality import InputError, assess_quality


def sample():
    return {
        "request_id": "req-quality-001",
        "asset_reference": "axisbat_synthetic_001",
        "source": {
            "source_type": "user_supplied",
            "source_reference": "synthetic-source-001",
            "captured_at": "2026-12-23T00:00:00Z",
            "source_version": "fixture-1"
        },
        "assessment_at": "2026-12-23T01:00:00Z",
        "observations": [
            {
                "index": 0, "parameter": "voltage", "source_value": "400000", "source_unit": "mV",
                "canonical_value": "400.000", "canonical_unit": "V",
                "source_timestamp": "2026-12-23T00:10:00Z", "observed_at_utc": "2026-12-23T00:10:00.000000Z",
                "sensor_reference": "synthetic-v-sensor", "quality_code": "illustrative",
                "source_reference": "synthetic-source-001", "status": "normalised", "duplicate_in_request": False
            },
            {
                "index": 1, "parameter": "temperature", "source_value": "25", "source_unit": "°C",
                "canonical_value": "25", "canonical_unit": "°C",
                "source_timestamp": "2026-12-23T00:11:00Z", "observed_at_utc": "2026-12-23T00:11:00.000000Z",
                "sensor_reference": "synthetic-t-sensor", "quality_code": "illustrative",
                "source_reference": "synthetic-source-001", "status": "normalised", "duplicate_in_request": False
            }
        ]
    }


class BatteryQualityTests(unittest.TestCase):
    def test_clean_data_returns_descriptive_pass_not_verification(self):
        result = assess_quality(sample())
        self.assertEqual(result["assessment"]["status"], "descriptive_checks_passed")
        self.assertEqual(result["assessment"]["verification_state"], "not_verified")
        self.assertTrue(result["assessment"]["human_review_required"])

    def test_missing_source_metadata_rejected(self):
        data = sample()
        del data["source"]["source_reference"]
        with self.assertRaises(InputError):
            assess_quality(data)

    def test_unsupported_observation_flagged(self):
        data = sample()
        data["observations"][0]["status"] = "unsupported"
        result = assess_quality(data)
        self.assertEqual(result["assessment"]["metrics"]["unsupported_observations"], 1)
        self.assertIn("UNSUPPORTED_NORMALISATION", [x["code"] for x in result["findings"]])

    def test_exact_duplicates_detected_and_retained(self):
        data = sample()
        data["observations"].append(deepcopy(data["observations"][0]))
        result = assess_quality(data)
        self.assertEqual(result["assessment"]["metrics"]["exact_duplicates"], 1)
        self.assertEqual(len(result["evidence"]), 3)

    def test_conflicting_values_at_same_parameter_timestamp(self):
        data = sample()
        conflicting = deepcopy(data["observations"][0])
        conflicting["index"] = 2
        conflicting["source_value"] = "410000"
        data["observations"].append(conflicting)
        result = assess_quality(data)
        self.assertEqual(result["assessment"]["metrics"]["conflict_groups"], 1)
        self.assertIn("CONFLICTING_OBSERVATIONS", [x["code"] for x in result["findings"]])

    def test_stale_flag_only_when_policy_supplied(self):
        data = sample()
        data["policy"] = {"max_age_seconds": 60}
        result = assess_quality(data)
        self.assertEqual(result["assessment"]["metrics"]["observations_stale_by_policy"], 2)

    def test_future_timestamp_flagged_against_explicit_policy(self):
        data = sample()
        data["observations"][0]["observed_at_utc"] = "2026-12-23T02:00:00Z"
        data["observations"][0]["source_timestamp"] = "2026-12-23T02:00:00Z"
        data["policy"] = {"max_future_skew_seconds": 30}
        result = assess_quality(data)
        self.assertEqual(result["assessment"]["metrics"]["observations_future_by_policy"], 1)

    def test_missing_sensor_reference_detected_only_when_required(self):
        data = sample()
        data["observations"][0]["sensor_reference"] = None
        data["policy"] = {"require_sensor_reference": True}
        result = assess_quality(data)
        self.assertIn("SENSOR_REFERENCE_GAP", [x["code"] for x in result["findings"]])

    def test_source_reference_mismatch_is_reported(self):
        data = sample()
        data["observations"][0]["source_reference"] = "other-source"
        result = assess_quality(data)
        self.assertIn("SOURCE_REFERENCE_MISMATCH", [x["code"] for x in result["findings"]])

    def test_generic_source_type_requires_review(self):
        data = sample()
        data["source"]["source_type"] = "other"
        result = assess_quality(data)
        self.assertEqual(result["assessment"]["status"], "insufficient_evidence")

    def test_unknown_fields_rejected(self):
        data = sample()
        data["untrusted_verified"] = True
        with self.assertRaises(InputError):
            assess_quality(data)

    def test_timestamp_without_timezone_rejected(self):
        data = sample()
        data["observations"][0]["source_timestamp"] = "2026-12-23T00:10:00"
        with self.assertRaises(InputError):
            assess_quality(data)

    def test_non_finite_value_rejected(self):
        data = sample()
        data["observations"][0]["source_value"] = "NaN"
        with self.assertRaises(InputError):
            assess_quality(data)

    def test_policy_completeness_and_quality_code_requirements(self):
        data = sample()
        data["observations"][0]["quality_code"] = None
        data["policy"] = {"require_quality_code": True, "minimum_completeness_percent": 100}
        result = assess_quality(data)
        codes = [x["code"] for x in result["findings"]]
        self.assertIn("QUALITY_CODE_GAP", codes)
        self.assertIn("COMPLETENESS_BELOW_POLICY", codes)

    def test_utc_timestamp_must_match_original_instant(self):
        data = sample()
        data["observations"][0]["observed_at_utc"] = "2026-12-23T02:10:00Z"
        result = assess_quality(data)
        self.assertIn("TIMESTAMP_NORMALISATION_MISMATCH", [x["code"] for x in result["findings"]])

    def test_source_capture_after_assessment_is_flagged(self):
        data = sample()
        data["source"]["captured_at"] = "2026-12-23T02:00:00Z"
        result = assess_quality(data)
        self.assertIn("SOURCE_CAPTURE_AFTER_ASSESSMENT", [x["code"] for x in result["findings"]])

    def test_missing_observation_reference_rejected(self):
        data = sample()
        del data["observations"][0]["source_reference"]
        with self.assertRaises(InputError):
            assess_quality(data)


if __name__ == "__main__":
    unittest.main()
