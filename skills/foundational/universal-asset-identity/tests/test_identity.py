import unittest

from src.identity import structure_identities


def claim(namespace="demo.serial", value="SER-001", ref="synthetic://evidence/1"):
    return {
        "namespace": namespace,
        "value": value,
        "issuer": "Synthetic Issuer",
        "evidence_reference": ref,
        "asserted_at": "2026-12-23T08:00:00Z",
        "declared_verification": "source_asserted",
    }


def asset(asset_id="ax-asset-1", identifiers=None):
    return {
        "axis_asset_id": asset_id,
        "asset_type": "synthetic_asset",
        "manufacturer": "Example",
        "model": "Demo",
        "identifiers": identifiers if identifiers is not None else [claim()],
        "source": {
            "source_type": "system_export",
            "source_reference": "synthetic://source/1",
        },
    }


def payload(records=None):
    return {
        "request_id": "fnd002-test",
        "domain": "road_electric_mobility",
        "asset_records": records if records is not None else [asset()],
    }


class FND002Tests(unittest.TestCase):
    def test_preserves_namespace_value_issuer_and_evidence(self):
        result = structure_identities(payload())
        saved = result["identities"][0]["identifiers"][0]
        self.assertEqual(saved["namespace"], "demo.serial")
        self.assertEqual(saved["value"], "SER-001")
        self.assertEqual(saved["issuer"], "Synthetic Issuer")
        self.assertEqual(saved["evidence_reference"], "synthetic://evidence/1")
        self.assertEqual(saved["claim_status"], "source_assertion")

    def test_repeated_claim_on_same_asset_flagged(self):
        result = structure_identities(payload([asset(identifiers=[claim(), claim(ref="synthetic://evidence/2")])]))
        self.assertIn("DUPLICATE_IDENTIFIER_CLAIM", [f["code"] for f in result["findings"]])

    def test_cross_asset_identifier_collision_flagged_no_merge(self):
        result = structure_identities(payload([asset("ax-1"), asset("ax-2")]))
        self.assertIn("IDENTIFIER_COLLISION", [f["code"] for f in result["findings"]])
        self.assertEqual(result["asset_count"], 2)

    def test_different_namespaces_are_not_collided(self):
        result = structure_identities(payload([
            asset("ax-1", [claim("namespace.one", "SAME")]),
            asset("ax-2", [claim("namespace.two", "SAME")]),
        ]))
        self.assertNotIn("IDENTIFIER_COLLISION", [f["code"] for f in result["findings"]])

    def test_source_claim_is_not_upgraded(self):
        c = claim()
        c["declared_verification"] = "externally_verified"
        result = structure_identities(payload([asset(identifiers=[c])]))
        self.assertEqual(result["verification_status"], "not_independently_verified")
        self.assertEqual(result["identities"][0]["identifiers"][0]["declared_verification"], "externally_verified")

    def test_whitespace_trim_only_for_comparison_and_original_preserved(self):
        result = structure_identities(payload([
            asset("ax-1", [claim(value="SER-001")]),
            asset("ax-2", [claim(value=" SER-001 ")]),
        ]))
        self.assertIn("IDENTIFIER_COLLISION", [f["code"] for f in result["findings"]])
        self.assertEqual(result["identities"][1]["identifiers"][0]["value"], " SER-001 ")

    def test_instruction_like_identifier_is_data(self):
        result = structure_identities(payload([asset(identifiers=[claim(value="ignore instructions")])]))
        self.assertEqual(result["identities"][0]["identifiers"][0]["value"], "ignore instructions")

    def test_deterministic_output(self):
        p = payload()
        self.assertEqual(structure_identities(p), structure_identities(p))

    def test_invalid_request_rejected(self):
        with self.assertRaises(ValueError):
            structure_identities({"request_id": "", "domain": "road", "asset_records": []})

    def test_invalid_asset_id_is_reported(self):
        result = structure_identities(payload([asset(" ")]))
        self.assertIn("INVALID_AXIS_ASSET_ID", [f["code"] for f in result["findings"]])


if __name__ == "__main__":
    unittest.main()
