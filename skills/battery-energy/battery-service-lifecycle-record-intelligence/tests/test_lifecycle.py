import unittest
from src.lifecycle import assess

def sample():
 return {"asset_ref":"AX-SYN-LIFE-1","events":[{"event_ref":"EV-1","event_type":"maintenance","occurred_at":"2026-01-01T10:00:00Z","recorded_at":"2026-01-01T11:00:00Z","source_ref":"SRC-1","provider_ref":"PROV-1","description":"Synthetic scheduled inspection","component_ref":"PACK-1","evidence_refs":["DOC-1"]}]}

class LifecycleTests(unittest.TestCase):
 def test_valid_event_structured(self): self.assertEqual(assess(sample())["status"],"structured")
 def test_missing_evidence_flagged(self):
  p=sample(); p["events"][0]["evidence_refs"]=[]; self.assertTrue(assess(p)["flags"])
 def test_missing_component_flagged(self):
  p=sample(); del p["events"][0]["component_ref"]; self.assertTrue(assess(p)["flags"])
 def test_timezone_required(self):
  p=sample(); p["events"][0]["occurred_at"]="2026-01-01T10:00:00"
  with self.assertRaises(ValueError): assess(p)
 def test_recorded_before_occurred_flagged(self):
  p=sample(); p["events"][0]["recorded_at"]="2025-12-31T10:00:00Z"; self.assertTrue(assess(p)["flags"])
 def test_duplicate_event_ref_flagged(self):
  p=sample(); p["events"].append(dict(p["events"][0])); self.assertTrue(any(x.startswith("duplicate_event_reference") for x in assess(p)["flags"]))
 def test_unsupported_event_type_rejected(self):
  p=sample(); p["events"][0]["event_type"]="battery_safe"
  with self.assertRaises(ValueError): assess(p)
 def test_unknown_field_rejected(self):
  p=sample(); p["events"][0]["verified"]=True
  with self.assertRaises(ValueError): assess(p)
 def test_missing_provider_rejected(self):
  p=sample(); del p["events"][0]["provider_ref"]
  with self.assertRaises(ValueError): assess(p)
 def test_claims_remain_unverified(self):
  p=sample(); p["events"][0]["ownership_claim"]="claimed-owner"; p["events"][0]["custody_claim"]="claimed-custodian"
  r=assess(p); self.assertFalse(r["ownership_verified"]); self.assertEqual(r["event_records"][0]["ownership_claim"],"claimed-owner")
 def test_warranty_not_determined(self):
  p=sample(); p["events"][0]["warranty_ref"]="W-1"; self.assertFalse(assess(p)["warranty_determined"])
 def test_timezone_and_human_review(self):
  r=assess(sample()); self.assertTrue(r["human_review_required"]); self.assertEqual(r["verification_state"],"not_verified")

if __name__=="__main__": unittest.main()
