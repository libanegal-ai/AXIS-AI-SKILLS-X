import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import run
class Tests(unittest.TestCase):
 def test_synthetic(self):
  out=run({"request_id":"SYN-3","asset_ref":"SYN-A1","configuration_refs":["SYN-C1"],"notice":{"notice_ref":"SYN-N1","source_ref":"SYN-S1","target_configuration_refs":["SYN-C1"],"published_date":"2026-11-01"}}); self.assertTrue(out["human_review_required"]); self.assertEqual(out["skill_version"],"0.1.0")
 def test_invalid_shape(self):
  with self.assertRaises(ValueError): run({"bad":1})
if __name__=="__main__": unittest.main()
