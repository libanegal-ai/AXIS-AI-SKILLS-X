import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skill import analyse_flow

BASE={"segment_ref":"segment-01","jurisdiction_ref":"jur-01","source_ref":"synthetic-aggregate","window_start":"2026-12-24T10:00:00Z","window_end":"2026-12-24T10:10:00Z","vehicle_count":120,"mean_speed_kph":32.5}

class TrafficFlowTests(unittest.TestCase):
    def test_aggregate_rate(self):
        out=analyse_flow(BASE,purpose="flow_summary",tenant_ref="t")
        self.assertEqual(out["vehicles_per_minute"],12.0)
        self.assertIsNone(out["congestion_classification"])
    def test_optional_speed(self):
        out=analyse_flow({k:v for k,v in BASE.items() if k!="mean_speed_kph"},purpose="flow_summary",tenant_ref="t")
        self.assertIsNone(out["mean_speed_kph"])
    def test_zero_count(self):
        self.assertEqual(analyse_flow({**BASE,"vehicle_count":0},purpose="flow_summary",tenant_ref="t")["vehicles_per_minute"],0)
    def test_negative_count_rejected(self):
        with self.assertRaises(ValueError): analyse_flow({**BASE,"vehicle_count":-1},purpose="flow_summary",tenant_ref="t")
    def test_boolean_count_rejected(self):
        with self.assertRaises(ValueError): analyse_flow({**BASE,"vehicle_count":True},purpose="flow_summary",tenant_ref="t")
    def test_negative_speed_rejected(self):
        with self.assertRaises(ValueError): analyse_flow({**BASE,"mean_speed_kph":-2},purpose="flow_summary",tenant_ref="t")
    def test_non_finite_speed_rejected(self):
        with self.assertRaises(ValueError): analyse_flow({**BASE,"mean_speed_kph":float("nan")},purpose="flow_summary",tenant_ref="t")
    def test_positive_window_required(self):
        with self.assertRaises(ValueError): analyse_flow({**BASE,"window_end":BASE["window_start"]},purpose="flow_summary",tenant_ref="t")
    def test_timezone_required(self):
        with self.assertRaises(ValueError): analyse_flow({**BASE,"window_start":"2026-12-24T10:00:00"},purpose="flow_summary",tenant_ref="t")
    def test_identifying_fields_rejected(self):
        with self.assertRaises(ValueError): analyse_flow({**BASE,"vehicle_id":"car-123"},purpose="flow_summary",tenant_ref="t")
    def test_tenant_required(self):
        with self.assertRaises(ValueError): analyse_flow(BASE,purpose="flow_summary",tenant_ref="")
    def test_purpose_allowlist(self):
        with self.assertRaises(ValueError): analyse_flow(BASE,purpose="signal_control",tenant_ref="t")
    def test_digest_deterministic(self):
        a=analyse_flow(BASE,purpose="flow_summary",tenant_ref="t")
        b=analyse_flow(BASE,purpose="flow_summary",tenant_ref="t")
        self.assertEqual(a["source_record_sha256"],b["source_record_sha256"])

if __name__ == "__main__":
    unittest.main()
