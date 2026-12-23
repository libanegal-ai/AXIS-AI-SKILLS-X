import unittest
from src.triage import triage

def sample():
 return {"notices":[{"notice_ref":"N-1","notice_type":"recall","issuer_name":"Synthetic issuer","source_ref":"SRC-1","published_at":"2026-01-01T10:00:00Z","summary":"Synthetic recall notice","affected_identifiers":["MODEL-X"],"evidence_refs":["DOC-1"]}],"assets":[{"asset_ref":"BAT-1","identifiers":["MODEL-X","SERIAL-1"]}]}

class TriageTests(unittest.TestCase):
 def test_exact_identifier_candidate_match(self): self.assertEqual(len(triage(sample())["candidate_matches"]),1)
 def test_match_not_verified(self): self.assertEqual(triage(sample())["candidate_matches"][0]["verification_state"],"not_verified")
 def test_no_false_negative_safety_claim(self): self.assertTrue(triage(sample())["unmatched_assets_may_be_affected"])
 def test_missing_evidence_flagged(self):
  p=sample(); p["notices"][0]["evidence_refs"]=[]; self.assertTrue(triage(p)["flags"])
 def test_missing_identifiers_flagged(self):
  p=sample(); p["notices"][0]["affected_identifiers"]=[]; self.assertTrue(triage(p)["flags"])
 def test_duplicate_notice_ref_flagged(self):
  p=sample(); p["notices"].append(dict(p["notices"][0])); self.assertTrue(any(x.startswith("duplicate_notice_reference") for x in triage(p)["flags"]))
 def test_timezone_required(self):
  p=sample(); p["notices"][0]["published_at"]="2026-01-01T10:00:00"
  with self.assertRaises(ValueError): triage(p)
 def test_effective_before_publication_flagged(self):
  p=sample(); p["notices"][0]["effective_at"]="2025-12-31T10:00:00Z"; self.assertTrue(triage(p)["flags"])
 def test_unknown_notice_type_rejected(self):
  p=sample(); p["notices"][0]["notice_type"]="hazard_confirmed"
  with self.assertRaises(ValueError): triage(p)
 def test_unknown_field_rejected(self):
  p=sample(); p["notices"][0]["authentic"]=True
  with self.assertRaises(ValueError): triage(p)
 def test_unmatched_asset_not_declared_safe(self):
  p=sample(); p["assets"][0]["identifiers"]=["OTHER"]; r=triage(p)
  self.assertEqual(r["candidate_matches"],[]); self.assertTrue(r["unmatched_assets_may_be_affected"])
 def test_human_review_and_no_safety_decision(self):
  r=triage(sample()); self.assertTrue(r["human_review_required"]); self.assertEqual(r["safety_decision"],"not_provided")
 def test_issuer_not_authenticated(self): self.assertFalse(triage(sample())["notice_authenticity_verified"])

if __name__=="__main__": unittest.main()
