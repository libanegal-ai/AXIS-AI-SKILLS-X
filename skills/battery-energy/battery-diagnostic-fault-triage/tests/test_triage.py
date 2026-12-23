import unittest
from src.triage import triage

def sample():
 return {"asset_ref":"AX-SYN-1","application":"EV","mapping_rules":[{"fault_code":"PTEST1","triage_label":"investigate","evidence_required":["OEM diagnostic procedure","technician inspection"]}],"observations":[{"fault_code":"PTEST1","observed_at":"2026-01-01T12:00:00Z","source_ref":"synthetic-a","description":"reported voltage deviation","severity_label":"caller-medium"}]}

class TriageTests(unittest.TestCase):
 def test_structures_mapped_record(self):
  r=triage(sample()); self.assertEqual(r["status"],"structured"); self.assertEqual(r["groups"][0]["caller_mapping"]["triage_label"],"investigate")
 def test_unmapped_code_flagged(self):
  p=sample(); p["mapping_rules"]=[]; self.assertIn("unmapped_fault_code:PTEST1",triage(p)["flags"])
 def test_duplicate_code_preserves_records(self):
  p=sample(); p["observations"].append(dict(p["observations"][0],source_ref="synthetic-b"))
  r=triage(p); self.assertEqual(len(r["records"]),2); self.assertIn("repeated_fault_code:PTEST1",r["flags"])
 def test_conflicting_description_flagged(self):
  p=sample(); p["observations"].append(dict(p["observations"][0],description="different source description"))
  self.assertIn("conflicting_descriptions:PTEST1",triage(p)["flags"])
 def test_conflicting_severity_flagged(self):
  p=sample(); p["observations"].append(dict(p["observations"][0],severity_label="caller-high"))
  self.assertIn("conflicting_severity_labels:PTEST1",triage(p)["flags"])
 def test_timezone_required(self):
  p=sample(); p["observations"][0]["observed_at"]="2026-01-01T12:00:00"
  with self.assertRaises(ValueError): triage(p)
 def test_source_required(self):
  p=sample(); p["observations"][0]["source_ref"]=""
  with self.assertRaises(ValueError): triage(p)
 def test_duplicate_mapping_rejected(self):
  p=sample(); p["mapping_rules"].append(p["mapping_rules"][0])
  with self.assertRaises(ValueError): triage(p)
 def test_unknown_input_field_rejected(self):
  p=sample(); p["surprise"]=1
  with self.assertRaises(ValueError): triage(p)
 def test_no_safety_decision(self):
  r=triage(sample()); self.assertEqual(r["safety_decision"],"not_provided"); self.assertTrue(r["human_review_required"])
 def test_empty_observations_rejected(self):
  p=sample(); p["observations"]=[]
  with self.assertRaises(ValueError): triage(p)
 def test_required_mapping_evidence_deduplicated(self):
  p=sample(); p["observations"].append(dict(p["observations"][0],fault_code="PTEST2",source_ref="synthetic-b")); p["mapping_rules"].append({"fault_code":"PTEST2","triage_label":"review","evidence_required":["OEM diagnostic procedure"]})
  self.assertEqual(triage(p)["evidence_checklist"],["OEM diagnostic procedure","technician inspection"])

if __name__=="__main__": unittest.main()
