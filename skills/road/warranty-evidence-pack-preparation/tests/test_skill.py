import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import run
class Tests(unittest.TestCase):
 def test_synthetic(self):
  out=run({"request_id":"SYN-4","asset_ref":"SYN-A1","evidence":[{"evidence_ref":"SYN-E1","evidence_type":"service_record","source_ref":"SYN-S1"}],"required_evidence_types":["service_record","purchase_record"]})
  self.assertTrue(out["human_review_required"]); self.assertFalse(out["warranty_entitlement_determined"]); self.assertEqual(out["missing_evidence_types"],["purchase_record"])
 def test_invalid_shape(self):
  with self.assertRaises(ValueError): run({"bad":1})
if __name__=="__main__": unittest.main()
