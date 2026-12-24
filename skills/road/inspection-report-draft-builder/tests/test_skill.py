import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skill import run


class InspectionReportDraftBuilderTests(unittest.TestCase):
    def payload(self):
        return {
            "request_id": "SYN-REQ-01",
            "asset_ref": "SYN-ASSET-01",
            "inspection_ref": "SYN-INSP-01",
            "inspection_date": "2026-12-24",
            "inspector_ref": "SYN-INSPECTOR-01",
            "source_ref": "SYN-SOURCE-01",
            "findings": [
                {
                    "finding_ref": "SYN-F-01",
                    "category": "observation",
                    "description": "Synthetic note: visible surface mark recorded.",
                    "evidence_refs": ["SYN-EVIDENCE-01"]
                },
                {
                    "finding_ref": "SYN-F-02",
                    "category": "measurement",
                    "description": "Synthetic supplied measurement: 12.5 units.",
                    "evidence_refs": []
                }
            ]
        }

    def test_structures_supplied_findings_in_order(self):
        out = run(self.payload())
        self.assertEqual(out["finding_count"], 2)
        self.assertEqual(out["findings"][0]["finding_ref"], "SYN-F-01")
        self.assertEqual(out["findings"][1]["sequence"], 2)

    def test_requires_human_review_and_makes_no_safety_claim(self):
        out = run(self.payload())
        self.assertTrue(out["human_review_required"])
        self.assertFalse(out["safety_or_roadworthiness_determined"])
        self.assertFalse(out["evidence_authenticity_verified"])

    def test_flags_missing_evidence_context(self):
        out = run(self.payload())
        self.assertTrue(any("no linked evidence" in x for x in out["missing_context"]))

    def test_empty_findings_is_draft_with_missing_context(self):
        p = self.payload()
        p["findings"] = []
        out = run(p)
        self.assertEqual(out["finding_count"], 0)
        self.assertTrue(out["missing_context"])

    def test_rejects_duplicate_finding_refs(self):
        p = self.payload()
        p["findings"][1]["finding_ref"] = p["findings"][0]["finding_ref"]
        with self.assertRaisesRegex(ValueError, "finding_ref_duplicate"):
            run(p)

    def test_rejects_unknown_category(self):
        p = self.payload()
        p["findings"][0]["category"] = "critical"
        with self.assertRaisesRegex(ValueError, "finding_category_invalid"):
            run(p)

    def test_rejects_invalid_date(self):
        p = self.payload()
        p["inspection_date"] = "24-12-2026"
        with self.assertRaisesRegex(ValueError, "inspection_date_invalid"):
            run(p)

    def test_rejects_unexpected_payload_fields(self):
        p = self.payload()
        p["vin"] = "NOT-USED"
        with self.assertRaisesRegex(ValueError, "payload_fields_mismatch"):
            run(p)

    def test_rejects_duplicate_evidence_refs(self):
        p = self.payload()
        p["findings"][0]["evidence_refs"] = ["SYN-E1", "SYN-E1"]
        with self.assertRaisesRegex(ValueError, "evidence_refs_duplicates"):
            run(p)

    def test_rejects_oversized_findings_list(self):
        p = self.payload()
        p["findings"] = [p["findings"][0]] * 251
        with self.assertRaisesRegex(ValueError, "findings_invalid"):
            run(p)


if __name__ == "__main__":
    unittest.main()
