import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import run
class Tests(unittest.TestCase):
 def payload(self):
  return {"request_id":"SYN-6","sessions":[{"session_ref":"SYN-CHG-1","asset_ref":"SYN-EV-1","energy_kwh":24.5,"duration_minutes":35,"started_at":"2026-12-01T10:00:00Z","ended_at":"2026-12-01T10:35:00Z","source_ref":"SYN-SRC-1"}]}
 def test_average_power(self):
  out=run(self.payload()); self.assertAlmostEqual(out["sessions"][0]["average_power_kw"],42.0)
 def test_no_safety_claim(self):
  out=run(self.payload()); self.assertFalse(out["battery_health_assessed"]); self.assertEqual(out["charger_control_action"],"none")
 def test_zero_duration_rejected(self):
  p=self.payload(); p["sessions"][0]["duration_minutes"]=0
  with self.assertRaises(ValueError): run(p)
 def test_naive_timestamp_rejected(self):
  p=self.payload(); p["sessions"][0]["started_at"]="2026-12-01T10:00:00"
  with self.assertRaises(ValueError): run(p)
if __name__=="__main__": unittest.main()
