import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skill import run


class MaintenanceHistoryRecordLinkingTests(unittest.TestCase):
    def payload(self):
        return {
            "request_id": "SYN-REQ-02",
            "target_asset_ref": "SYN-ASSET-A",
            "records": [
                {"record_ref":"SYN-R2","asset_ref":"SYN-ASSET-A","service_date":"2026-05-10","event_type":"inspection","summary":"Synthetic inspection entry","source_ref":"SYN-SRC-2","odometer_value":12000,"odometer_unit":"km"},
                {"record_ref":"SYN-R1","asset_ref":"SYN-ASSET-A","service_date":"2026-01-10","event_type":"service","summary":"Synthetic service entry","source_ref":"SYN-SRC-1","odometer_value":10000,"odometer_unit":"km"},
                {"record_ref":"SYN-R3","asset_ref":"SYN-ASSET-B","service_date":"2026-03-10","event_type":"repair","summary":"Other asset record","source_ref":"SYN-SRC-3","odometer_value":5000,"odometer_unit":"km"}
            ]
        }

    def test_exact_asset_reference_records_are_linked_and_sorted(self):
        out = run(self.payload())
        self.assertEqual(out["linked_record_count"], 2)
        self.assertEqual([x["record_ref"] for x in out["linked_records"]], ["SYN-R1","SYN-R2"])

    def test_non_matching_asset_is_excluded(self):
        out = run(self.payload())
        self.assertEqual(out["excluded_record_count"], 1)
        self.assertEqual(out["excluded_records"][0]["reason"], "asset_reference_not_exact_match")

    def test_history_and_authenticity_are_not_claimed(self):
        out = run(self.payload())
        self.assertFalse(out["asset_identity_independently_verified"])
        self.assertFalse(out["service_history_completeness_verified"])
        self.assertFalse(out["record_authenticity_verified"])
        self.assertTrue(out["human_review_required"])

    def test_odometer_decrease_is_only_a_review_flag(self):
        p = self.payload()
        p["records"][0]["odometer_value"] = 9000
        out = run(p)
        self.assertEqual(out["odometer_review_flags"][0]["flag"], "odometer_value_decreased")

    def test_same_date_order_is_deterministic(self):
        p = self.payload()
        p["records"][1]["service_date"] = p["records"][0]["service_date"]
        out = run(p)
        self.assertEqual([x["record_ref"] for x in out["linked_records"]], ["SYN-R1","SYN-R2"])

    def test_rejects_duplicate_record_refs(self):
        p = self.payload()
        p["records"][1]["record_ref"] = p["records"][0]["record_ref"]
        with self.assertRaisesRegex(ValueError, "record_ref_duplicate"):
            run(p)

    def test_rejects_invalid_odometer_unit(self):
        p = self.payload()
        p["records"][0]["odometer_unit"] = "parsecs"
        with self.assertRaisesRegex(ValueError, "odometer_unit_invalid"):
            run(p)

    def test_rejects_unit_without_odometer_value(self):
        p = self.payload()
        p["records"][0]["odometer_value"] = None
        with self.assertRaisesRegex(ValueError, "odometer_unit_requires_value"):
            run(p)

    def test_rejects_invalid_date(self):
        p = self.payload()
        p["records"][0]["service_date"] = "10/05/2026"
        with self.assertRaisesRegex(ValueError, "service_date_invalid"):
            run(p)

    def test_rejects_unexpected_fields(self):
        p = self.payload()
        p["records"][0]["vin"] = "SYN-VIN"
        with self.assertRaisesRegex(ValueError, "record_0_fields_mismatch"):
            run(p)

    def test_rejects_oversized_record_list(self):
        p = self.payload()
        p["records"] = p["records"] * 167
        with self.assertRaisesRegex(ValueError, "records_invalid"):
            run(p)


if __name__ == "__main__":
    unittest.main()
