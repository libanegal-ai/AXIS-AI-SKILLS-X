import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import run
class Tests(unittest.TestCase):
 def payload(self):
  return {"request_id":"SYN-2","records":[{"asset_ref":"SYN-A1","record_ref":"SYN-R1","category":"service","status":"open","event_date":"2026-12-01","source_ref":"SYN-S1"}]}
 def test_valid(self):
  out=run(self.payload()); self.assertTrue(out["human_review_required"]); self.assertEqual(out["skill_version"],"0.1.0")
 def test_no_approval_claim(self):
  out=run(self.payload()); self.assertFalse(out["predictive_failure_probability"] is None)
 def test_bad_shape(self):
  with self.assertRaises(ValueError): run({"bad":True})
if __name__=="__main__": unittest.main()
