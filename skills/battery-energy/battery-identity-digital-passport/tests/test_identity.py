import unittest

from src.identity import InputError, assess_identity


def sample_payload():
    return {
        "request_id": "req-synthetic-001",
        "tenant_namespace": "tenant-demo",
        "application_context": "road_vehicle",
        "asset_type": "battery_pack",
        "manufacturer": "Example Motors (synthetic)",
        "model": "Pack-X (synthetic)",
        "chemistry": "declared-LFP",
        "identifiers": [{
            "identifier_type": "manufacturer_serial",
            "value": "SYNTHETIC-PACK-0001",
            "source_type": "user_declaration",
            "source_reference": "synthetic-fixture-001",
            "captured_at": "2026-12-23T00:00:00Z"
        }]
    }


class BatteryIdentityTests(unittest.TestCase):
    def test_valid_payload_returns_provisional_identity(self):
        result = assess_identity(sample_payload())
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["identity_state"], "provisional")
        self.assertTrue(result["axis_asset_reference"].startswith("axisbat_"))
        self.assertTrue(result["human_review_required"])

    def test_same_payload_is_deterministic(self):
        payload = sample_payload()
        self.assertEqual(
            assess_identity(payload)["axis_asset_reference"],
            assess_identity(payload)["axis_asset_reference"],
        )

    def test_identifier_order_does_not_change_reference(self):
        payload = sample_payload()
        second = dict(payload["identifiers"][0])
        second.update({
            "identifier_type": "fleet_asset_id",
            "value": "SYNTHETIC-FLEET-77",
        })
        payload["identifiers"].append(second)
        first_ref = assess_identity(payload)["axis_asset_reference"]
        payload["identifiers"].reverse()
        self.assertEqual(first_ref, assess_identity(payload)["axis_asset_reference"])

    def test_missing_namespace_does_not_mint_reference(self):
        payload = sample_payload()
        payload["tenant_namespace"] = None
        result = assess_identity(payload)
        self.assertIsNone(result["axis_asset_reference"])
        self.assertEqual(result["identity_state"], "pending_namespace")

    def test_unknown_fields_rejected(self):
        payload = sample_payload()
        payload["is_verified"] = True
        with self.assertRaises(InputError):
            assess_identity(payload)

    def test_unsupported_context_rejected(self):
        payload = sample_payload()
        payload["application_context"] = "aircraft_propulsion"
        with self.assertRaises(InputError):
            assess_identity(payload)

    def test_timezone_required(self):
        payload = sample_payload()
        payload["identifiers"][0]["captured_at"] = "2026-12-23T00:00:00"
        with self.assertRaises(InputError):
            assess_identity(payload)

    def test_empty_identifier_rejected(self):
        payload = sample_payload()
        payload["identifiers"][0]["value"] = " "
        with self.assertRaises(InputError):
            assess_identity(payload)

    def test_duplicate_identifiers_are_flagged_not_silently_removed(self):
        payload = sample_payload()
        payload["identifiers"].append(dict(payload["identifiers"][0]))
        result = assess_identity(payload)
        self.assertTrue(any("Duplicate identifier" in item for item in result["warnings"]))
        self.assertEqual(len(result["identifiers"]), 2)

    def test_identity_output_never_claims_authentication(self):
        result = assess_identity(sample_payload())
        joined = " ".join(result["warnings"] + result["limitations"]).lower()
        self.assertIn("not been authenticated", joined)
        self.assertIn("does not prove legal ownership", joined)


if __name__ == "__main__":
    unittest.main()
