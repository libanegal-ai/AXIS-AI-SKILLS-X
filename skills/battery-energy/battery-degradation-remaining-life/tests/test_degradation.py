import unittest
from src.degradation import analyse

def sample():
    return {"asset_ref":"AX-TEST-1","chemistry":"LFP","application":"stationary_storage","rated_capacity_kwh":100,"minimum_span_days":30,"end_of_life_retention_fraction":0.8,"observations":[{"timestamp":"2025-01-01T00:00:00Z","measured_capacity_kwh":100,"source_ref":"synthetic-a"},{"timestamp":"2025-03-02T00:00:00Z","measured_capacity_kwh":98,"source_ref":"synthetic-b"},{"timestamp":"2025-05-01T00:00:00Z","measured_capacity_kwh":96,"source_ref":"synthetic-c"}]}

class DegradationTests(unittest.TestCase):
    def test_trend_and_scenario(self):
        r=analyse(sample()); self.assertEqual(r["status"],"rul_scenario_available"); self.assertLess(r["trend"]["slope_retention_per_day"],0); self.assertIsNotNone(r["rul_scenario"])
    def test_no_threshold_no_rul(self):
        p=sample(); p.pop("end_of_life_retention_fraction"); self.assertIsNone(analyse(p)["rul_scenario"])
    def test_insufficient_span(self):
        p=sample(); p["minimum_span_days"]=500; self.assertEqual(analyse(p)["status"],"insufficient_evidence")
    def test_two_observations_no_trend(self):
        p=sample(); p["observations"]=p["observations"][:2]; self.assertIsNone(analyse(p)["trend"])
    def test_duplicate_timestamp_rejected(self):
        p=sample(); p["observations"][1]["timestamp"]=p["observations"][0]["timestamp"]
        with self.assertRaises(ValueError): analyse(p)
    def test_timezone_required(self):
        p=sample(); p["observations"][0]["timestamp"]="2025-01-01T00:00:00"
        with self.assertRaises(ValueError): analyse(p)
    def test_source_required(self):
        p=sample(); p["observations"][0]["source_ref"]=""
        with self.assertRaises(ValueError): analyse(p)
    def test_bad_threshold_rejected(self):
        p=sample(); p["end_of_life_retention_fraction"]=1.1
        with self.assertRaises(ValueError): analyse(p)
    def test_bad_rated_capacity_rejected(self):
        p=sample(); p["rated_capacity_kwh"]=0
        with self.assertRaises(ValueError): analyse(p)
    def test_no_declining_slope_no_rul(self):
        p=sample(); p["observations"][2]["measured_capacity_kwh"]=101
        self.assertIsNone(analyse(p)["rul_scenario"])
    def test_output_requires_human_review(self):
        r=analyse(sample()); self.assertTrue(r["human_review_required"]); self.assertEqual(r["verification_state"],"not_verified")
    def test_duplicate_input_fields_rejected(self):
        p=sample(); p["surprise"]=1
        with self.assertRaises(ValueError): analyse(p)

if __name__=="__main__": unittest.main()
