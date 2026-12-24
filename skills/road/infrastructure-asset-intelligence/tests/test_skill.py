import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skill import assess_asset

BASE = {"asset_ref":"asset-001","asset_type":"road_sign","jurisdiction_ref":"jur-01","authority_ref":"authority-01","condition":"operational","observed_at":"2026-12-24T10:00:00Z","source_ref":"synthetic-source","confidence":0.9}

class InfrastructureAssetTests(unittest.TestCase):
    def test_operational_record(self):
        out = assess_asset(BASE, purpose="inventory", tenant_ref="tenant-a")
        self.assertEqual(out["review_status"], "human_review_required")
        self.assertFalse(out["maintenance_follow_up_flag"])
    def test_damage_flags_follow_up(self):
        r = {**BASE, "condition":"damaged"}
        self.assertTrue(assess_asset(r, purpose="condition_review", tenant_ref="t")["maintenance_follow_up_flag"])
    def test_missing_asset_flags_follow_up(self):
        r = {**BASE, "condition":"missing"}
        self.assertTrue(assess_asset(r, purpose="inventory", tenant_ref="t")["maintenance_follow_up_flag"])
    def test_unknown_condition_flags_review(self):
        r = {**BASE, "condition":"unknown"}
        self.assertTrue(assess_asset(r, purpose="condition_review", tenant_ref="t")["maintenance_follow_up_flag"])
    def test_timezone_required(self):
        with self.assertRaises(ValueError):
            assess_asset({**BASE, "observed_at":"2026-12-24T10:00:00"}, purpose="inventory", tenant_ref="t")
    def test_confidence_range(self):
        with self.assertRaises(ValueError):
            assess_asset({**BASE, "confidence":1.2}, purpose="inventory", tenant_ref="t")
    def test_authority_reference_required(self):
        r = dict(BASE); r["authority_ref"] = ""
        with self.assertRaises(ValueError):
            assess_asset(r, purpose="inventory", tenant_ref="t")
    def test_purpose_allowlist(self):
        with self.assertRaises(ValueError):
            assess_asset(BASE, purpose="enforcement", tenant_ref="t")
    def test_tenant_context_required(self):
        with self.assertRaises(ValueError):
            assess_asset(BASE, purpose="inventory", tenant_ref="")
    def test_source_digest_deterministic(self):
        a = assess_asset(BASE, purpose="inventory", tenant_ref="t")
        b = assess_asset(BASE, purpose="inventory", tenant_ref="t")
        self.assertEqual(a["source_record_sha256"], b["source_record_sha256"])
    def test_unsupported_type_rejected(self):
        with self.assertRaises(ValueError):
            assess_asset({**BASE, "asset_type":"aircraft"}, purpose="inventory", tenant_ref="t")

if __name__ == "__main__":
    unittest.main()
