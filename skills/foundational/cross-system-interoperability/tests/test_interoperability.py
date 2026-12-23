import unittest

from src.interoperability import map_contract_record


def field(name, kind="string", required=True):
    return {"name": name, "type": kind, "required": required}


def payload(record=None, mapping=None, source_version="1.0", target_version="2.0"):
    return {
        "request_id": "fnd009-test",
        "source_contract": {
            "system_id": "system-a", "contract_id": "asset-v1", "version": source_version,
            "supported_versions": ["1.0"], "fields": [field("asset_ref"), field("capacity", "number", False), field("extra", "string", False)]
        },
        "target_contract": {
            "system_id": "system-b", "contract_id": "mobility-asset-v2", "version": target_version,
            "supported_versions": ["2.0"], "fields": [field("asset_id"), field("energy_capacity", "number", False)]
        },
        "field_map": mapping if mapping is not None else [
            {"source_field": "asset_ref", "target_field": "asset_id"},
            {"source_field": "capacity", "target_field": "energy_capacity"}
        ],
        "record": record if record is not None else {"asset_ref": "SYN-001", "capacity": 42.5, "extra": "keep separately"}
    }


class FND009Tests(unittest.TestCase):
    def test_explicit_mapping(self):
        result = map_contract_record(payload())
        self.assertEqual(result["mapped_record"]["asset_id"], "SYN-001")
        self.assertEqual(result["mapped_record"]["energy_capacity"], 42.5)

    def test_unmapped_fields_preserved_separately(self):
        result = map_contract_record(payload())
        self.assertEqual(result["unmapped_source_fields"], ["extra"])
        self.assertTrue(result["human_review_required"])

    def test_required_source_field_missing(self):
        result = map_contract_record(payload(record={"capacity": 4}))
        self.assertEqual(result["status"], "needs_review")

    def test_target_type_mismatch(self):
        result = map_contract_record(payload(record={"asset_ref": 55, "capacity": 4}))
        self.assertIn("FIELD_TYPE_MISMATCH", [f["code"] for f in result["findings"]])

    def test_boolean_not_accepted_as_number(self):
        result = map_contract_record(payload(record={"asset_ref": "A", "capacity": True}))
        self.assertIn("FIELD_TYPE_MISMATCH", [f["code"] for f in result["findings"]])

    def test_unsupported_contract_version_rejected(self):
        with self.assertRaises(ValueError):
            map_contract_record(payload(source_version="9.9"))

    def test_unknown_source_field_rejected(self):
        p = payload(mapping=[{"source_field":"missing","target_field":"asset_id"}])
        with self.assertRaises(ValueError):
            map_contract_record(p)

    def test_unknown_target_field_rejected(self):
        p = payload(mapping=[{"source_field":"asset_ref","target_field":"not_in_contract"}])
        with self.assertRaises(ValueError):
            map_contract_record(p)

    def test_duplicate_target_mapping_rejected(self):
        p = payload(mapping=[
            {"source_field":"asset_ref","target_field":"asset_id"},
            {"source_field":"capacity","target_field":"asset_id"}
        ])
        with self.assertRaises(ValueError):
            map_contract_record(p)

    def test_deterministic_output(self):
        p = payload()
        self.assertEqual(map_contract_record(p), map_contract_record(p))

    def test_no_coercion(self):
        result = map_contract_record(payload(record={"asset_ref": 123, "capacity": "42"}))
        self.assertEqual(result["mapped_record"], {})

    def test_source_and_target_contract_metadata_returned(self):
        result = map_contract_record(payload())
        self.assertEqual(result["source_contract"]["system_id"], "system-a")
        self.assertEqual(result["target_contract"]["system_id"], "system-b")

    def test_unmapped_target_required_field_reported(self):
        p = payload(mapping=[{"source_field":"asset_ref","target_field":"asset_id"}])
        p["target_contract"]["fields"][1]["required"] = True
        result = map_contract_record(p)
        self.assertIn("TARGET_REQUIRED_FIELD_UNMAPPED", [f["code"] for f in result["findings"]])


if __name__ == "__main__":
    unittest.main()
