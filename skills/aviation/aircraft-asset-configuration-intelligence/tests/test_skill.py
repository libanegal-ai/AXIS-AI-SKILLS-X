import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skill import assess

BASE = {"tenant_ref":"tenant-a","asset_ref":"asset-001","source_ref":"synthetic-fixture","observed_at":"2026-12-24T10:00:00Z","evidence_refs":["evidence-001"]}

class SkillTests(unittest.TestCase):
    def test_valid_record_is_informational(self):
        out=assess(BASE, tenant_ref="tenant-a")
        self.assertEqual(out["result_class"], "INFORMATIONAL")
        self.assertTrue(out["human_review_required"])
        self.assertFalse(out["operational_control_issued"])
    def test_tenant_required(self):
        with self.assertRaises(ValueError): assess(BASE, tenant_ref="")
    def test_tenant_isolation(self):
        with self.assertRaises(ValueError): assess(BASE, tenant_ref="tenant-b")
    def test_forbidden_control_fields(self):
        with self.assertRaises(ValueError): assess({**BASE,"actuator_command":"RUN"}, tenant_ref="tenant-a")
    def test_timezone_required(self):
        with self.assertRaises(ValueError): assess({**BASE,"observed_at":"2026-12-24T10:00:00"}, tenant_ref="tenant-a")
    def test_evidence_required(self):
        with self.assertRaises(ValueError): assess({**BASE,"evidence_refs":[]}, tenant_ref="tenant-a")
    def test_purpose_allowlist(self):
        with self.assertRaises(ValueError): assess(BASE, tenant_ref="tenant-a", purpose="control")
    def test_digest_deterministic(self):
        self.assertEqual(assess(BASE, tenant_ref="tenant-a")["record_sha256"], assess(BASE, tenant_ref="tenant-a")["record_sha256"])

if __name__ == "__main__": unittest.main()
