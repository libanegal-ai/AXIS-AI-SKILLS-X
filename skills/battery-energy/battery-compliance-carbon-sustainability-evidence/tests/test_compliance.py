import unittest
from src.compliance import screen

def sample():
 return {"asset_ref":"BAT16","assessment_date":"2026-12-23","market_jurisdictions":["UK-GB","EU"],"product_context":{"battery_category":"industrial","chemistry":"LFP","market_role":"manufacturer","capacity_kwh":5},"legal_register":[{"obligation_id":"UK-REG-1","jurisdiction":"UK-GB","source_title":"UK battery producer requirements","source_reference":"GOV.UK guidance","version":"2026-10","effective_from":"2026-01-01","applicability":"applicable","required_evidence":["producer_registration"]},{"obligation_id":"EU-REG-1","jurisdiction":"EU","source_title":"EU Batteries Regulation","source_reference":"Regulation (EU) 2023/1542","version":"consolidated-2026","effective_from":"2024-02-18","applicability":"applicable","required_evidence":["technical_documentation"]}],"evidence":[{"evidence_id":"E1","evidence_type":"producer_registration","source_ref":"DOC1","status":"provided"},{"evidence_id":"E2","evidence_type":"technical_documentation","source_ref":"DOC2","status":"provided"}]}
class ComplianceTests(unittest.TestCase):
 def test_all_supplied_evidence_present(self): self.assertEqual(screen(sample())["assessment_status"],"evidence_pack_screened")
 def test_missing_evidence_detected(self):
  p=sample(); p["evidence"]=p["evidence"][:1]; self.assertEqual(screen(p)["assessment_status"],"insufficient_evidence")
 def test_territory_filter(self): self.assertEqual(len(screen(sample())["obligation_results"]),2)
 def test_outside_territory_ignored(self):
  p=sample(); p["market_jurisdictions"]=["EU"]; self.assertEqual(len(screen(p)["obligation_results"]),1)
 def test_other_market_flag(self):
  p=sample(); p["market_jurisdictions"]=["OTHER"]; self.assertIn("other_market_requires_country_specific_legal_register",screen(p)["flags"])
 def test_requires_review_blocks_clear_screen(self):
  p=sample(); p["legal_register"][0]["applicability"]="requires_review"; self.assertEqual(screen(p)["assessment_status"],"insufficient_evidence")
 def test_not_yet_effective_blocks_clear_screen(self):
  p=sample(); p["legal_register"][0]["effective_from"]="2027-01-01"; self.assertEqual(screen(p)["assessment_status"],"insufficient_evidence")
 def test_duplicate_obligation_rejected(self):
  p=sample(); p["legal_register"].append(dict(p["legal_register"][0]))
  with self.assertRaises(ValueError): screen(p)
 def test_bad_register_date_rejected(self):
  p=sample(); p["legal_register"][0]["effective_from"]="bad"
  with self.assertRaises(ValueError): screen(p)
 def test_timezone_required(self):
  p=sample(); p["evidence"][0]["recorded_at"]="2026-01-01T10:00:00"
  with self.assertRaises(ValueError): screen(p)
 def test_expired_or_unverified_flag(self):
  p=sample(); p["evidence"][0]["status"]="unverified"; self.assertIn("expired_or_unverified_evidence_present",screen(p)["flags"])
 def test_carbon_methodology_gaps(self):
  p=sample(); p["carbon_data"]={"verification_state":"not_verified"}; self.assertTrue(any(x.startswith("carbon_methodology_missing") for x in screen(p)["flags"]))
 def test_no_compliance_certification(self):
  r=screen(sample()); self.assertFalse(r["compliance_certified"]); self.assertTrue(r["human_review_required"])
 def test_unknown_fields_rejected(self):
  p=sample(); p["product_context"]["safe_to_sell"]=True
  with self.assertRaises(ValueError): screen(p)
 def test_bad_jurisdiction_rejected(self):
  p=sample(); p["market_jurisdictions"]=["GLOBAL"]
  with self.assertRaises(ValueError): screen(p)
 def test_carbon_data_must_be_object(self):
  p=sample(); p["carbon_data"]=[]
  with self.assertRaises(ValueError): screen(p)
if __name__=="__main__": unittest.main()
