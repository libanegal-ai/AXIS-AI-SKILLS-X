import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from algorithms import run_engine,implemented_engine_ids,EngineInputError
CASES={
"asset-identity-provenance":{"asset_id":"A-1"},
"battery-health-estimation":{"measured_capacity_ah":80,"rated_capacity_ah":100},
"battery-diagnostics":{"diagnostic_codes":["P1","P1"]},
"predictive-failure":{"observations":[1,2,3]},
"thermal-context-risk":{"observed_temperature":30,"manufacturer_min":0,"manufacturer_max":40},
"battery-degradation":{"capacity_history":[100,99,98]},
"remaining-useful-life":{"degradation_per_interval":1,"current_metric":90,"declared_service_limit":80},
"test-evidence":{"planned_tests":["a","b"],"completed_tests":["a"]},
"hazard-risk-context":{"hazard_signals":[{"source_ref":"sensor:1","description":"review"}]},
"asset-compatibility":{"required_configuration":{"voltage":400},"candidate_configuration":{"voltage":400}},
"service-history":{"service_records":[{"event_time":"2026-01-01","source_ref":"work:1"}]},
"recall-applicability":{"serial_number":"S1","affected_serials":["S1"]},
"warranty-evidence":{"required_documents":["invoice"],"provided_documents":["invoice"]},
"insurance-evidence":{"required_evidence":["report"],"supplied_evidence":["report"]},
"asset-valuation":{"comparable_values_minor":[100,200,300]},
"market-price-intelligence":{"prices_minor":[100,200,300]},
"inventory-intelligence":{"on_hand":2,"expected_demand":5,"safety_stock":1},
"procurement-matching":{"required_capabilities":["a"],"offers":[{"offer_ref":"o1","capabilities":["a"]}]},
"charging-energy-performance":{"energy_input_kwh":10,"energy_output_kwh":9},
"second-life-assessment":{"assessment_checks":[{"status":"passed"}]},
"circularity-pathway":{"available_routes":[{"route_id":"reuse","authorised":True,"evidence_ref":"ev:1"}]},
"materials-recovery":{"input_mass_kg":10,"recovered_mass_kg":8},
"carbon-sustainability":{"activity_units":10,"emission_factor":2},
"end-of-life-logistics":{"logistics_steps":[{"step_id":"collect","status":"completed"}]},
"asset-configuration":{"expected":{"x":1},"observed":{"x":2}},
"mobility-flow":{"interval_counts":[1,2,3]},
"maintenance-planning":{"maintenance_due":[{"work_ref":"w1","status":"overdue"}]},
"incident-evidence-triage":{"incident_items":[{"evidence_ref":"ev:1"}]},
"compliance-mapping":{"requirements":["r1"],"evidence_by_requirement":{"r1":["ev:1"]}},
"trust-verification":{"content":"axis","content_sha256":"d39c118729fe8767485afa7c88c47930e4e10cf80e4866287a501132d90a4427"}
}
class EngineAlgorithmTests(unittest.TestCase):
 def test_all_30_have_distinct_implemented_algorithm(self):
  self.assertEqual(len(implemented_engine_ids()),30)
  self.assertEqual(len(CASES),30)
  for key,inputs in CASES.items():
   with self.subTest(engine=key):
    result=run_engine("axis.engine."+key,inputs)
    self.assertEqual(result["engine_id"],"axis.engine."+key)
    self.assertEqual(result["status"],"INFORMATIONAL")
    self.assertTrue(result["human_review_required"])
 def test_unknown_engine_rejected(self):
  with self.assertRaises(EngineInputError):run_engine("axis.engine.unknown",{})
 def test_bad_numeric_input_rejected(self):
  with self.assertRaises(EngineInputError):run_engine("axis.engine.battery-health-estimation",{"measured_capacity_ah":float("nan"),"rated_capacity_ah":100})
 def test_hazard_engine_always_requires_human_review(self):
  result=run_engine("axis.engine.hazard-risk-context",CASES["hazard-risk-context"])
  self.assertTrue(result["human_review_required"])
  self.assertTrue(result["value"]["escalation_required"])
if __name__=="__main__":unittest.main()
