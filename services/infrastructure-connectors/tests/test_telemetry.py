import sys, unittest
from pathlib import Path
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from telemetry import TelemetryRejected, assess_telemetry

class TelemetryQualityTests(unittest.TestCase):
    def call(self, **overrides):
        args = dict(tenant_ref="t1", authenticated_tenant_ref="t1", source_ref="src1",
            asset_ref="asset1", observed_at="2026-12-24T11:59:00Z",
            received_at="2026-12-24T12:00:00Z", measurements={"temperature_c": 22.5},
            approved_fields=frozenset({"temperature_c"}),
            now=datetime(2026,12,24,12,0,tzinfo=timezone.utc))
        args.update(overrides)
        return assess_telemetry(**args)
    def test_current_data_is_informational_and_non_actuating(self):
        result=self.call()
        self.assertEqual(result["freshness"],"CURRENT")
        self.assertEqual(len(result["payload_sha256"]),64)
        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["operational_action_issued"])
    def test_stale_data_is_flagged_not_treated_as_safe(self):
        result=self.call(observed_at="2026-12-24T11:00:00Z")
        self.assertEqual(result["freshness"],"STALE")
        self.assertIn("STALE_SOURCE_DATA",result["quality_flags"])
    def test_rejects_cross_tenant(self):
        with self.assertRaisesRegex(TelemetryRejected,"tenant scope"): self.call(authenticated_tenant_ref="t2")
    def test_rejects_unapproved_measurement_field(self):
        with self.assertRaisesRegex(TelemetryRejected,"allowlisted"): self.call(measurements={"pressure":3})
    def test_rejects_timezone_naive_time(self):
        with self.assertRaisesRegex(TelemetryRejected,"timezone"): self.call(observed_at="2026-12-24T11:59:00")
    def test_rejects_far_future_observation(self):
        with self.assertRaisesRegex(TelemetryRejected,"future"): self.call(observed_at="2026-12-24T12:10:00Z")
    def test_rejects_boolean_measurement(self):
        with self.assertRaisesRegex(TelemetryRejected,"finite scalar"): self.call(measurements={"temperature_c":True})
    def test_rejects_invalid_age_policy(self):
        with self.assertRaisesRegex(TelemetryRejected,"positive integer"): self.call(max_age_seconds=0)
if __name__ == "__main__": unittest.main()
