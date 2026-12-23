import unittest
from src.charging import analyse

def sample():
 return {"asset_ref":"AX-SYN-CHARGE-1","sessions":[{"session_ref":"S1","started_at":"2026-01-01T10:00:00Z","ended_at":"2026-01-01T12:00:00Z","energy_delivered_kwh":40,"energy_input_kwh":44,"measurement_boundary":"battery_dc","input_boundary":"battery_dc","output_boundary":"battery_dc","cost_amount_minor":600,"currency":"USD","source_ref":"synthetic"}]}

class ChargingTests(unittest.TestCase):
 def test_duration_and_power(self):
  r=analyse(sample())["session_metrics"][0]; self.assertEqual(r["duration_hours"],2); self.assertEqual(r["average_delivered_power_kw"],20)
 def test_comparable_boundary_ratio(self):
  self.assertAlmostEqual(analyse(sample())["session_metrics"][0]["input_to_delivered_ratio"],40/44)
 def test_incomparable_boundary_flag(self):
  p=sample(); p["sessions"][0]["output_boundary"]="charger_ac"; self.assertTrue(analyse(p)["flags"])
 def test_cost_per_kwh(self):
  self.assertEqual(analyse(sample())["session_metrics"][0]["cost_per_delivered_kwh_minor"],15)
 def test_zero_delivered_cost_is_none(self):
  p=sample(); p["sessions"][0]["energy_delivered_kwh"]=0; self.assertIsNone(analyse(p)["session_metrics"][0]["cost_per_delivered_kwh_minor"])
 def test_naive_timestamp_rejected(self):
  p=sample(); p["sessions"][0]["started_at"]="2026-01-01T10:00:00"
  with self.assertRaises(ValueError): analyse(p)
 def test_end_before_start_rejected(self):
  p=sample(); p["sessions"][0]["ended_at"]="2025-12-31T10:00:00Z"
  with self.assertRaises(ValueError): analyse(p)
 def test_negative_energy_rejected(self):
  p=sample(); p["sessions"][0]["energy_delivered_kwh"]=-1
  with self.assertRaises(ValueError): analyse(p)
 def test_missing_provenance_flagged(self):
  p=sample(); del p["sessions"][0]["source_ref"]; self.assertTrue(analyse(p)["flags"])
 def test_invalid_currency_rejected(self):
  p=sample(); p["sessions"][0]["currency"]="usd"
  with self.assertRaises(ValueError): analyse(p)
 def test_unknown_field_rejected(self):
  p=sample(); p["sessions"][0]["efficiency_guess"]=0.9
  with self.assertRaises(ValueError): analyse(p)
 def test_human_review_and_unverified(self):
  r=analyse(sample()); self.assertTrue(r["human_review_required"]); self.assertEqual(r["verification_state"],"not_verified")

if __name__=="__main__": unittest.main()
