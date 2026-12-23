import unittest
from copy import deepcopy

from src.ingestion import InputError, normalise_payload


def payload():
    return {
        "request_id": "req-batdata-001",
        "application_context": "road_vehicle",
        "asset_reference": "axisbat_synthetic_001",
        "source": {
            "source_type": "user_supplied",
            "source_reference": "synthetic-fixture",
            "captured_at": "2026-12-23T03:00:00+03:00",
            "source_version": "fixture-1"
        },
        "observations": [
            {"parameter": "voltage", "value": 400000, "unit": "mV", "observed_at": "2026-12-23T03:00:00+03:00"},
            {"parameter": "temperature", "value": 77, "unit": "°F", "observed_at": "2026-12-23T00:00:00Z"},
            {"parameter": "energy", "value": 2.5, "unit": "kWh", "observed_at": "2026-12-23T00:00:00Z"}
        ]
    }


class BatteryIngestionTests(unittest.TestCase):
    def test_supported_units_are_normalised(self):
        result = normalise_payload(payload())
        self.assertEqual(result["observations"][0]["canonical_value"], "400.000")
        self.assertEqual(result["observations"][0]["canonical_unit"], "V")
        self.assertEqual(result["observations"][1]["canonical_unit"], "°C")
        self.assertAlmostEqual(float(result["observations"][1]["canonical_value"]), 25.0)
        self.assertEqual(result["observations"][2]["canonical_value"], "2500.0")
        self.assertEqual(result["summary"]["normalised"], 3)

    def test_original_unit_and_value_are_preserved(self):
        result = normalise_payload(payload())
        self.assertEqual(result["observations"][0]["source_value"], "400000")
        self.assertEqual(result["observations"][0]["source_unit"], "mV")

    def test_timezone_is_preserved_and_utc_added(self):
        result = normalise_payload(payload())
        first = result["observations"][0]
        self.assertEqual(first["source_timestamp"], "2026-12-23T03:00:00+03:00")
        self.assertEqual(first["observed_at_utc"], "2026-12-23T00:00:00.000000Z")

    def test_unsupported_unit_is_preserved_not_guessed(self):
        data = payload()
        data["observations"][0]["unit"] = "miles"
        result = normalise_payload(data)
        self.assertEqual(result["observations"][0]["status"], "unsupported")
        self.assertIsNone(result["observations"][0]["canonical_value"])
        self.assertEqual(result["observations"][0]["source_unit"], "miles")
        self.assertEqual(result["summary"]["unsupported"], 1)

    def test_duplicates_are_preserved_and_flagged(self):
        data = payload()
        data["observations"].append(deepcopy(data["observations"][0]))
        result = normalise_payload(data)
        self.assertEqual(result["summary"]["preserved_duplicates"], 1)
        self.assertEqual(len(result["observations"]), 4)
        self.assertTrue(result["observations"][-1]["duplicate_in_request"])

    def test_observation_order_is_preserved(self):
        result = normalise_payload(payload())
        self.assertEqual([x["index"] for x in result["observations"]], [0, 1, 2])

    def test_bool_is_not_accepted_as_number(self):
        data = payload()
        data["observations"][0]["value"] = True
        with self.assertRaises(InputError):
            normalise_payload(data)

    def test_nan_is_rejected(self):
        data = payload()
        data["observations"][0]["value"] = "NaN"
        with self.assertRaises(InputError):
            normalise_payload(data)

    def test_naive_timestamp_is_rejected(self):
        data = payload()
        data["observations"][0]["observed_at"] = "2026-12-23T00:00:00"
        with self.assertRaises(InputError):
            normalise_payload(data)

    def test_unsupported_context_is_rejected(self):
        data = payload()
        data["application_context"] = "aircraft"
        with self.assertRaises(InputError):
            normalise_payload(data)

    def test_unknown_payload_field_is_rejected(self):
        data = payload()
        data["tenant_id"] = "untrusted"
        with self.assertRaises(InputError):
            normalise_payload(data)

    def test_soc_fraction_is_converted_to_percent(self):
        data = payload()
        data["observations"] = [{
            "parameter": "state_of_charge",
            "value": "0.75",
            "unit": "fraction",
            "observed_at": "2026-12-23T00:00:00Z"
        }]
        result = normalise_payload(data)
        self.assertEqual(result["observations"][0]["canonical_value"], "75.00")
        self.assertEqual(result["observations"][0]["canonical_unit"], "%")

    def test_kelvin_is_converted_to_celsius(self):
        data = payload()
        data["observations"] = [{
            "parameter": "temperature",
            "value": "298.15",
            "unit": "K",
            "observed_at": "2026-12-23T00:00:00Z"
        }]
        result = normalise_payload(data)
        self.assertEqual(result["observations"][0]["canonical_value"], "25.00")

    def test_missing_source_reference_is_rejected(self):
        data = payload()
        del data["source"]["source_reference"]
        with self.assertRaises(InputError):
            normalise_payload(data)


if __name__ == "__main__":
    unittest.main()
