import unittest
from src.valuation import analyse

def sample():
 return {"asset_ref":"BAT-14","currency":"USD","valuation_date":"2026-12-01","rated_capacity_kwh":80,"observed_capacity_kwh":72,"comparables":[{"comparable_ref":"C1","amount_minor":500000,"observed_at":"2026-10-01T10:00:00Z","source_ref":"SRC1"},{"comparable_ref":"C2","amount_minor":600000,"observed_at":"2026-10-02T10:00:00Z","source_ref":"SRC2"},{"comparable_ref":"C3","amount_minor":700000,"observed_at":"2026-10-03T10:00:00Z","source_ref":"SRC3"}]}

class ValuationTests(unittest.TestCase):
 def test_median_comparable_scenario(self): self.assertEqual(analyse(sample())["scenario"]["median_amount_minor"],600000)
 def test_adjustment_factor_is_explicit(self):
  p=sample(); p["adjustment_factor"]=0.9; self.assertEqual(analyse(p)["scenario"]["adjusted_scenario_amount_minor"],540000)
 def test_limited_sample_flagged(self):
  p=sample(); p["comparables"].pop(); self.assertIn("limited_comparable_sample",analyse(p)["flags"])
 def test_stale_comparable_flagged(self):
  p=sample(); p["comparables"][0]["observed_at"]="2025-01-01T10:00:00Z"; self.assertTrue(any(x.startswith("stale_comparable") for x in analyse(p)["flags"]))
 def test_future_comparable_flagged(self):
  p=sample(); p["comparables"][0]["observed_at"]="2027-01-01T10:00:00Z"; self.assertTrue(any(x.startswith("future_dated") for x in analyse(p)["flags"]))
 def test_timezone_required(self):
  p=sample(); p["comparables"][0]["observed_at"]="2026-10-01T10:00:00"
  with self.assertRaises(ValueError): analyse(p)
 def test_invalid_currency_rejected(self):
  p=sample(); p["currency"]="usd"
  with self.assertRaises(ValueError): analyse(p)
 def test_negative_amount_rejected(self):
  p=sample(); p["comparables"][0]["amount_minor"]=-1
  with self.assertRaises(ValueError): analyse(p)
 def test_duplicate_comparable_flagged(self):
  p=sample(); p["comparables"].append(dict(p["comparables"][0])); self.assertTrue(any(x.startswith("duplicate_comparable") for x in analyse(p)["flags"]))
 def test_capacity_context_ratio(self): self.assertAlmostEqual(analyse(sample())["scenario"]["capacity_retention_ratio"],0.9)
 def test_incomplete_capacity_context_flagged(self):
  p=sample(); del p["observed_capacity_kwh"]; self.assertIn("capacity_context_incomplete",analyse(p)["flags"])
 def test_value_not_verified(self):
  r=analyse(sample()); self.assertFalse(r["market_value_verified"]); self.assertTrue(r["human_review_required"])
 def test_unknown_field_rejected(self):
  p=sample(); p["guaranteed_price"]=999
  with self.assertRaises(ValueError): analyse(p)
 def test_zero_comparables_rejected(self):
  p=sample(); p["comparables"]=[]
  with self.assertRaises(ValueError): analyse(p)

if __name__=="__main__": unittest.main()
