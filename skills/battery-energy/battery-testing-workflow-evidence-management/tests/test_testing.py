import unittest
from src.testing import assess

def sample():
 return {"test_plan_ref":"PLAN-SYN-1","asset_ref":"AX-BAT-SYN-1","procedure_ref":"PROC-SYN-1","procedure_version":"1.0","workflow_state":"completed","tests":[{"test_ref":"T-1","test_type":"capacity_observation","operator_ref":"OP-1","equipment_ref":"EQ-1","calibration_evidence_ref":"CAL-1","result_state":"pass","acceptance_criteria_ref":"CRIT-1","measurements":[{"parameter":"capacity","value":98.2,"unit":"Ah","observed_at":"2026-01-01T12:00:00Z","source_ref":"MEAS-1"}],"evidence_refs":["EV-1"]}]}

class TestingTests(unittest.TestCase):
 def test_complete_record_structures(self): self.assertEqual(assess(sample())["status"],"structured")
 def test_missing_calibration_flagged(self):
  p=sample(); p["tests"][0]["calibration_evidence_ref"]=None; self.assertTrue(any(x.startswith("calibration_evidence_missing") for x in assess(p)["flags"]))
 def test_missing_criteria_flagged(self):
  p=sample(); p["tests"][0]["acceptance_criteria_ref"]=None; self.assertTrue(any(x.startswith("acceptance_criteria_reference_missing") for x in assess(p)["flags"]))
 def test_missing_evidence_flagged(self):
  p=sample(); p["tests"][0]["evidence_refs"]=[]; self.assertTrue(any(x.startswith("test_evidence_reference_missing") for x in assess(p)["flags"]))
 def test_result_without_measurement_flagged(self):
  p=sample(); p["tests"][0]["measurements"]=[]; self.assertTrue(any(x.startswith("result_without_measurements") for x in assess(p)["flags"]))
 def test_timezone_required(self):
  p=sample(); p["tests"][0]["measurements"][0]["observed_at"]="2026-01-01T12:00:00"
  with self.assertRaises(ValueError): assess(p)
 def test_invalid_result_rejected(self):
  p=sample(); p["tests"][0]["result_state"]="verified"
  with self.assertRaises(ValueError): assess(p)
 def test_duplicate_test_ref_flagged(self):
  p=sample(); p["tests"].append(dict(p["tests"][0]))
  self.assertIn("duplicate_test_reference",assess(p)["flags"])
 def test_completed_not_assessed_insufficient(self):
  p=sample(); p["tests"][0]["result_state"]="not_assessed"; self.assertEqual(assess(p)["status"],"insufficient_evidence")
 def test_completed_inconclusive_review(self):
  p=sample(); p["tests"][0]["result_state"]="inconclusive"; self.assertEqual(assess(p)["status"],"review_required")
 def test_unknown_field_rejected(self):
  p=sample(); p["tests"][0]["certified"]=True
  with self.assertRaises(ValueError): assess(p)
 def test_no_lab_or_release_claim(self):
  r=assess(sample()); self.assertFalse(r["laboratory_accreditation_verified"]); self.assertFalse(r["product_release_authorised"]); self.assertTrue(r["human_review_required"])

if __name__=="__main__": unittest.main()
