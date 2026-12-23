import unittest
from src.evidence import prepare

def sample():
 return {"claim_ref":"CLM-1","claim_type":"warranty","asset_ref":"BAT-1","source_ref":"FORM-1","policy_or_warranty_ref":"W-REF-1","required_evidence":["purchase_proof","service_history","test_report"],"provided_evidence":[{"evidence_ref":"DOC-1","evidence_type":"purchase_proof","source_ref":"SRC-1","recorded_at":"2026-01-01T10:00:00Z"},{"evidence_ref":"DOC-2","evidence_type":"service_history","source_ref":"SRC-2","recorded_at":"2026-01-02T10:00:00Z"},{"evidence_ref":"DOC-3","evidence_type":"test_report","source_ref":"SRC-3","recorded_at":"2026-01-03T10:00:00Z"}]}

class EvidenceTests(unittest.TestCase):
 def test_complete_checklist(self): self.assertTrue(prepare(sample())["summary"]["checklist_complete"])
 def test_missing_document_detected(self):
  p=sample(); p["provided_evidence"].pop(); self.assertIn("test_report",prepare(p)["missing_evidence_types"])
 def test_duplicate_evidence_ref_flagged(self):
  p=sample(); p["provided_evidence"].append(dict(p["provided_evidence"][0])); self.assertTrue(any(x.startswith("duplicate_evidence_reference") for x in prepare(p)["flags"]))
 def test_timezone_required(self):
  p=sample(); p["provided_evidence"][0]["recorded_at"]="2026-01-01T10:00:00"
  with self.assertRaises(ValueError): prepare(p)
 def test_missing_policy_ref_flagged(self):
  p=sample(); del p["policy_or_warranty_ref"]; self.assertIn("policy_or_warranty_reference_missing",prepare(p)["flags"])
 def test_unknown_claim_type_rejected(self):
  p=sample(); p["claim_type"]="approved"
  with self.assertRaises(ValueError): prepare(p)
 def test_unknown_top_level_field_rejected(self):
  p=sample(); p["claim_approved"]=True
  with self.assertRaises(ValueError): prepare(p)
 def test_evidence_source_required(self):
  p=sample(); del p["provided_evidence"][0]["source_ref"]
  with self.assertRaises(ValueError): prepare(p)
 def test_empty_evidence_flagged(self):
  p=sample(); p["provided_evidence"]=[]
  self.assertIn("no_evidence_items_supplied",prepare(p)["flags"])
 def test_duplicate_required_type_rejected(self):
  p=sample(); p["required_evidence"].append("purchase_proof")
  with self.assertRaises(ValueError): prepare(p)
 def test_claim_not_decided(self):
  r=prepare(sample()); self.assertFalse(r["claim_validity_determined"]); self.assertFalse(r["coverage_determined"])
 def test_human_review_and_unverified(self):
  r=prepare(sample()); self.assertTrue(r["human_review_required"]); self.assertEqual(r["verification_state"],"not_verified")
 def test_insurance_claim_supported(self):
  p=sample(); p["claim_type"]="insurance"; self.assertEqual(prepare(p)["claim_type"],"insurance")

if __name__=="__main__": unittest.main()
