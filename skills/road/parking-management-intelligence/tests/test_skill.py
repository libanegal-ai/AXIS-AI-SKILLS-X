import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skill import assess_parking_facility

BASE = {"facility_ref":"park-01","operator_ref":"operator-01","jurisdiction_ref":"jur-01","source_ref":"synthetic","observed_at":"2026-12-24T10:00:00Z","status":"open","total_spaces":100,"occupied_spaces":63}

class ParkingManagementTests(unittest.TestCase):
    def test_available_count_is_derived(self):
        out = assess_parking_facility(BASE, purpose="occupancy_review", tenant_ref="t1")
        self.assertEqual(out["available_spaces_estimate"], 37)
        self.assertFalse(out["availability_is_live"])
    def test_closed_facility_has_no_available_count(self):
        self.assertIsNone(assess_parking_facility({**BASE,"status":"closed"},purpose="inventory",tenant_ref="t")["available_spaces_estimate"])
    def test_restricted_facility_has_no_available_count(self):
        self.assertIsNone(assess_parking_facility({**BASE,"status":"restricted"},purpose="inventory",tenant_ref="t")["available_spaces_estimate"])
    def test_unknown_facility_has_no_available_count(self):
        self.assertIsNone(assess_parking_facility({**BASE,"status":"unknown"},purpose="inventory",tenant_ref="t")["available_spaces_estimate"])
    def test_occupied_cannot_exceed_capacity(self):
        with self.assertRaises(ValueError):
            assess_parking_facility({**BASE,"occupied_spaces":101},purpose="inventory",tenant_ref="t")
    def test_negative_capacity_rejected(self):
        with self.assertRaises(ValueError):
            assess_parking_facility({**BASE,"total_spaces":-1},purpose="inventory",tenant_ref="t")
    def test_boolean_count_rejected(self):
        with self.assertRaises(ValueError):
            assess_parking_facility({**BASE,"occupied_spaces":True},purpose="inventory",tenant_ref="t")
    def test_timezone_required(self):
        with self.assertRaises(ValueError):
            assess_parking_facility({**BASE,"observed_at":"2026-12-24T10:00:00"},purpose="inventory",tenant_ref="t")
    def test_tenant_required(self):
        with self.assertRaises(ValueError):
            assess_parking_facility(BASE,purpose="inventory",tenant_ref="")
    def test_purpose_allowlist(self):
        with self.assertRaises(ValueError):
            assess_parking_facility(BASE,purpose="payment",tenant_ref="t")
    def test_human_review_is_mandatory(self):
        self.assertEqual(assess_parking_facility(BASE,purpose="inventory",tenant_ref="t")["review_status"],"human_review_required")
    def test_digest_is_deterministic(self):
        a=assess_parking_facility(BASE,purpose="inventory",tenant_ref="t")
        b=assess_parking_facility(BASE,purpose="inventory",tenant_ref="t")
        self.assertEqual(a["source_record_sha256"],b["source_record_sha256"])

if __name__ == "__main__":
    unittest.main()
