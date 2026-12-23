import unittest
from src.compatibility import assess

def sample():
 return {"asset_ref":"AX-SYN-BAT-09","battery":{"chemistry":"LFP","nominal_voltage_v":51.2,"capacity_ah":100,"connector_id":"CONN-A","operating_voltage_min_v":40,"operating_voltage_max_v":58},"application":{"application_type":"stationary_storage","asset_model":"SYN-ESS-1"},"requirements":[{"attribute":"chemistry","operator":"equals","expected_value":"LFP","unit":"text","source_ref":"spec-1"},{"attribute":"nominal_voltage_v","operator":"min","expected_value":48,"unit":"V","source_ref":"spec-2"},{"attribute":"connector_id","operator":"one_of","expected_value":["CONN-A","CONN-B"],"unit":"identifier","source_ref":"spec-3"}]}

class CompatibilityTests(unittest.TestCase):
 def test_all_supplied_requirements_match(self): self.assertEqual(assess(sample())["status"],"matches_supplied_requirements")
 def test_mismatch_is_reported(self):
  p=sample(); p["battery"]["chemistry"]="NMC"; self.assertEqual(assess(p)["status"],"mismatch_found")
 def test_missing_optional_required_evidence(self):
  p=sample(); p["requirements"].append({"attribute":"energy_kwh","operator":"min","expected_value":4,"unit":"kWh","source_ref":"spec-4"}); self.assertEqual(assess(p)["status"],"insufficient_evidence")
 def test_one_of_operator(self): self.assertEqual(assess(sample())["requirement_results"][2]["result"],"match")
 def test_max_operator(self):
  p=sample(); p["requirements"].append({"attribute":"capacity_ah","operator":"max","expected_value":120,"unit":"Ah","source_ref":"spec-5"}); self.assertEqual(assess(p)["requirement_results"][-1]["result"],"match")
 def test_missing_source_rejected(self):
  p=sample(); p["requirements"][0]["source_ref"]=""
  with self.assertRaises(ValueError): assess(p)
 def test_unknown_attribute_rejected(self):
  p=sample(); p["requirements"][0]["attribute"]="battery_colour"
  with self.assertRaises(ValueError): assess(p)
 def test_unknown_field_rejected(self):
  p=sample(); p["battery"]["safe_to_install"]=True
  with self.assertRaises(ValueError): assess(p)
 def test_invalid_voltage_range_rejected(self):
  p=sample(); p["battery"]["operating_voltage_min_v"]=60
  with self.assertRaises(ValueError): assess(p)
 def test_nonfinite_number_rejected(self):
  p=sample(); p["battery"]["nominal_voltage_v"]=float("nan")
  with self.assertRaises(ValueError): assess(p)
 def test_numeric_operator_on_text_rejected(self):
  p=sample(); p["requirements"][0]["operator"]="min"
  with self.assertRaises(ValueError): assess(p)
 def test_no_installation_authorisation(self):
  r=assess(sample()); self.assertFalse(r["installation_authorised"]); self.assertTrue(r["human_review_required"])

if __name__=="__main__": unittest.main()
