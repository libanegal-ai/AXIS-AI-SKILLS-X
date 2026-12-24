import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skill import assess

class SafetySecuritySkillTests(unittest.TestCase):
    def setUp(self):
        self.record = {
            "tenant_ref": "tenant-test",
            "subject_ref": "pseudonymous-asset-or-event-001",
            "source_ref": "authorised-inspection-system",
            "observed_at": "2026-12-24T10:00:00Z",
            "evidence_refs": ["evidence://synthetic/001"],
            "observations": [{"observation_code": "OBS-001", "severity": 5,
                              "evidence_ref": "evidence://synthetic/001"}],
        }

    def test_emits_critical_human_review_without_action(self):
        result = assess(self.record, tenant_ref="tenant-test")
        self.assertEqual(result["priority_band"], "CRITICAL")
        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["automated_action_issued"])
        self.assertEqual(result["result_class"], "INFORMATIONAL")
        self.assertEqual(len(result["record_sha256"]), 64)

    def test_rejects_cross_tenant_input(self):
        with self.assertRaisesRegex(ValueError, "tenant scope mismatch"):
            assess(self.record, tenant_ref="other-tenant")

    def test_rejects_biometric_or_control_fields(self):
        for key in ("face_image", "biometric_template", "remote_unlock", "actuator_command"):
            bad = dict(self.record)
            bad[key] = "prohibited"
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "prohibited"):
                assess(bad, tenant_ref="tenant-test")

    def test_rejects_unreferenced_or_invalid_severity(self):
        bad = dict(self.record)
        bad["observations"] = [{"observation_code":"OBS-2","severity":6,
                                "evidence_ref":"evidence://synthetic/001"}]
        with self.assertRaisesRegex(ValueError, "severity"):
            assess(bad, tenant_ref="tenant-test")
        bad["observations"] = [{"observation_code":"OBS-2","severity":3,
                                "evidence_ref":"evidence://synthetic/not-provided"}]
        with self.assertRaisesRegex(ValueError, "supplied evidence"):
            assess(bad, tenant_ref="tenant-test")

if __name__ == "__main__":
    unittest.main()
