import unittest
from src.thermal import assess

def sample():
 return {"asset_ref":"AX-SYN-THERM-1","chemistry":"LFP","application":"stationary_storage","caller_policy":{"policy_ref":"caller-policy-synthetic","applicable_chemistry":"LFP","applicable_application":"stationary_storage","sensor_locations":["module-surface"],"review_threshold_c":45},"observations":[{"temperature":46,"unit":"C","observed_at":"2026-01-01T12:00:00Z","source_ref":"synthetic-a","sensor_ref":"sensor-1","location":"module-surface"}]}

class ThermalTests(unittest.TestCase):
 def test_caller_policy_event(self):
  r=assess(sample()); self.assertEqual(len(r["events"]),1); self.assertEqual(r["status"],"review_required")
 def test_no_policy_no_threshold_claim(self):
  p=sample(); p.pop("caller_policy"); r=assess(p); self.assertEqual(r["events"],[]); self.assertIn("no_applicable_caller_policy_supplied",r["flags"])
 def test_fahrenheit_conversion(self):
  p=sample(); p["observations"][0].update(temperature=113,unit="F"); self.assertAlmostEqual(assess(p)["observations"][0]["temperature_celsius"],45)
 def test_kelvin_conversion(self):
  p=sample(); p["observations"][0].update(temperature=318.15,unit="K"); self.assertAlmostEqual(assess(p)["observations"][0]["temperature_celsius"],45)
 def test_policy_context_mismatch(self):
  p=sample(); p["caller_policy"]["applicable_chemistry"]="NMC"; self.assertIn("caller_policy_context_mismatch",assess(p)["flags"])
 def test_location_outside_policy(self):
  p=sample(); p["observations"][0]["location"]="ambient"; self.assertTrue(any(x.startswith("sensor_location_not_covered") for x in assess(p)["flags"]))
 def test_timezone_required(self):
  p=sample(); p["observations"][0]["observed_at"]="2026-01-01T12:00:00"
  with self.assertRaises(ValueError): assess(p)
 def test_source_required(self):
  p=sample(); p["observations"][0]["source_ref"]=""
  with self.assertRaises(ValueError): assess(p)
 def test_sensor_required(self):
  p=sample(); p["observations"][0]["sensor_ref"]=""
  with self.assertRaises(ValueError): assess(p)
 def test_duplicate_input_field_rejected(self):
  p=sample(); p["extra"]=1
  with self.assertRaises(ValueError): assess(p)
 def test_conflicting_same_sensor_time(self):
  p=sample(); p["observations"].append(dict(p["observations"][0],temperature=42,source_ref="synthetic-b"))
  self.assertIn("conflicting_same_sensor_same_timestamp_observations",assess(p)["flags"])
 def test_no_safety_decision(self):
  r=assess(sample()); self.assertEqual(r["safety_decision"],"not_provided"); self.assertTrue(r["human_review_required"])

if __name__=="__main__": unittest.main()
