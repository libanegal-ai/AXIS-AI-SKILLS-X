import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import assess_work_zone
BASE={"work_zone_ref":"wz-01","jurisdiction_ref":"j-01","source_ref":"synthetic-record","work_type":"maintenance","status":"planned","start_time":"2026-12-25T08:00:00Z","end_time":"2026-12-25T16:00:00Z","lanes_affected":1,"reported_closure":True}
class WorkZoneTests(unittest.TestCase):
 def test_valid_record(self):
  out=assess_work_zone(BASE,tenant_ref="tenant")
  self.assertFalse(out["live_status_verified"])
  self.assertEqual(out["reported_status"],"planned")
 def test_missing_required_rejected(self):
  with self.assertRaises(ValueError): assess_work_zone({k:v for k,v in BASE.items() if k!="source_ref"},tenant_ref="t")
 def test_invalid_status_rejected(self):
  with self.assertRaises(ValueError): assess_work_zone({**BASE,"status":"open_now"},tenant_ref="t")
 def test_invalid_work_type_rejected(self):
  with self.assertRaises(ValueError): assess_work_zone({**BASE,"work_type":"surveillance"},tenant_ref="t")
 def test_naive_timestamp_rejected(self):
  with self.assertRaises(ValueError): assess_work_zone({**BASE,"start_time":"2026-12-25T08:00:00"},tenant_ref="t")
 def test_end_before_start_rejected(self):
  with self.assertRaises(ValueError): assess_work_zone({**BASE,"end_time":"2026-12-24T08:00:00Z"},tenant_ref="t")
 def test_negative_lanes_rejected(self):
  with self.assertRaises(ValueError): assess_work_zone({**BASE,"lanes_affected":-1},tenant_ref="t")
 def test_boolean_lanes_rejected(self):
  with self.assertRaises(ValueError): assess_work_zone({**BASE,"lanes_affected":True},tenant_ref="t")
 def test_individual_identifier_rejected(self):
  with self.assertRaises(ValueError): assess_work_zone({**BASE,"worker_id":"person-1"},tenant_ref="t")
 def test_tenant_required(self):
  with self.assertRaises(ValueError): assess_work_zone(BASE,tenant_ref="")
 def test_purpose_allowlist(self):
  with self.assertRaises(ValueError): assess_work_zone(BASE,tenant_ref="t",purpose="publish_alert")
 def test_digest_deterministic(self):
  self.assertEqual(assess_work_zone(BASE,tenant_ref="t")["source_record_sha256"],assess_work_zone(BASE,tenant_ref="t")["source_record_sha256"])
if __name__=="__main__": unittest.main()
