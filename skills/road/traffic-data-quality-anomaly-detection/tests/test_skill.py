import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import assess_observations
A={"segment_ref":"s1","window_start":"2026-12-24T10:00:00Z","window_end":"2026-12-24T10:05:00Z","vehicle_count":10,"source_ref":"synthetic"}
class QualityTests(unittest.TestCase):
 def test_valid_record(self): self.assertEqual(assess_observations([A],tenant_ref="t")["records_accepted_for_quality_review"],1)
 def test_empty_list_rejected(self):
  with self.assertRaises(ValueError): assess_observations([],tenant_ref="t")
 def test_over_limit_rejected(self):
  with self.assertRaises(ValueError): assess_observations([A]*501,tenant_ref="t")
 def test_negative_count_rejected(self):
  with self.assertRaises(ValueError): assess_observations([{**A,"vehicle_count":-1}],tenant_ref="t")
 def test_boolean_count_rejected(self):
  with self.assertRaises(ValueError): assess_observations([{**A,"vehicle_count":True}],tenant_ref="t")
 def test_identifiers_rejected(self):
  with self.assertRaises(ValueError): assess_observations([{**A,"registration_number":"ABC"}],tenant_ref="t")
 def test_timezone_required(self):
  with self.assertRaises(ValueError): assess_observations([{**A,"window_start":"2026-12-24T10:00:00"}],tenant_ref="t")
 def test_positive_window_required(self):
  with self.assertRaises(ValueError): assess_observations([{**A,"window_end":A["window_start"]}],tenant_ref="t")
 def test_duplicate_flagged(self):
  out=assess_observations([A,A],tenant_ref="t")
  self.assertIn("DUPLICATE_OBSERVATION_KEY",[x["code"] for x in out["issues"]])
 def test_overlap_flagged(self):
  b={**A,"window_start":"2026-12-24T10:04:00Z","window_end":"2026-12-24T10:09:00Z"}
  self.assertIn("OVERLAPPING_TIME_WINDOW",[x["code"] for x in assess_observations([A,b],tenant_ref="t")["issues"]])
 def test_zero_count_review_flag(self):
  self.assertIn("ZERO_COUNT_REVIEW",[x["code"] for x in assess_observations([{**A,"vehicle_count":0}],tenant_ref="t")["issues"]])
 def test_tenant_required(self):
  with self.assertRaises(ValueError): assess_observations([A],tenant_ref="")
 def test_deterministic_digest(self):
  self.assertEqual(assess_observations([A],tenant_ref="t")["source_records_sha256"],assess_observations([A],tenant_ref="t")["source_records_sha256"])
if __name__=="__main__": unittest.main()
