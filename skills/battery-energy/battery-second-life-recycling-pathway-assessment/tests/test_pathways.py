import unittest
from src.pathways import screen

def sample():
 return {"asset_ref":"BAT15","declared_chemistry":"LFP","evidence":[{"evidence_ref":"E1","evidence_type":"test_report","source_ref":"SRC1","recorded_at":"2026-01-01T10:00:00Z"}],"declarations":{"condition_report":"available","material_declaration":"LFP","capacity_test":"provided"},"pathway_criteria":[{"pathway":"repurpose","requirements":[{"attribute":"condition_report","expected_value":"available"},{"attribute":"capacity_test","expected_value":"provided"}]},{"pathway":"recycle","requirements":[{"attribute":"material_declaration","expected_value":"LFP"}]}]}

class PathwayTests(unittest.TestCase):
 def test_declared_pathway_criteria_match(self): self.assertTrue(screen(sample())["pathway_screening"][0]["declaration_match"])
 def test_mismatch_not_matched(self):
  p=sample(); p["declarations"]["capacity_test"]="missing"; self.assertFalse(screen(p)["pathway_screening"][0]["declaration_match"])
 def test_missing_attribute_flagged(self):
  p=sample(); del p["declarations"]["condition_report"]; self.assertTrue(screen(p)["missing_evidence"])
 def test_multiple_pathways_supported(self): self.assertEqual(len(screen(sample())["pathway_screening"]),2)
 def test_unknown_pathway_rejected(self):
  p=sample(); p["pathway_criteria"][0]["pathway"]="dispose"
  with self.assertRaises(ValueError): screen(p)
 def test_source_reference_required(self):
  p=sample(); del p["evidence"][0]["source_ref"]
  with self.assertRaises(ValueError): screen(p)
 def test_timezone_required(self):
  p=sample(); p["evidence"][0]["recorded_at"]="2026-01-01T10:00:00"
  with self.assertRaises(ValueError): screen(p)
 def test_duplicate_evidence_flagged(self):
  p=sample(); p["evidence"].append(dict(p["evidence"][0])); self.assertTrue(any(x.startswith("duplicate_evidence") for x in screen(p)["flags"]))
 def test_empty_evidence_flagged(self):
  p=sample(); p["evidence"]=[]; self.assertIn("no_supporting_evidence_references",screen(p)["flags"])
 def test_no_declarations_flagged(self):
  p=sample(); p["declarations"]={}; self.assertIn("no_asset_condition_or_material_declarations",screen(p)["flags"])
 def test_safety_never_approved(self):
  r=screen(sample()); self.assertFalse(r["safety_approval"]); self.assertFalse(r["pathway_authorised"])
 def test_human_review_mandatory(self):
  r=screen(sample()); self.assertTrue(r["human_review_required"]); self.assertEqual(r["verification_state"],"not_verified")
 def test_unknown_top_level_field_rejected(self):
  p=sample(); p["safe_to_reuse"]=True
  with self.assertRaises(ValueError): screen(p)
 def test_invalid_criteria_rejected(self):
  p=sample(); p["pathway_criteria"][0]["requirements"]="all good"
  with self.assertRaises(ValueError): screen(p)

if __name__=="__main__": unittest.main()
