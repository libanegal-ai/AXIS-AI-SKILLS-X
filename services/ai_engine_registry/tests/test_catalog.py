import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/ai_engine_registry/src"))
from catalog import ENGINES,DOMAINS,validate_catalogue,list_engines
class EngineCatalogueTests(unittest.TestCase):
 def test_exactly_thirty_unique_baseline_implemented_proposed_engines(self):
  self.assertTrue(validate_catalogue());self.assertEqual(len(ENGINES),30);self.assertEqual(len({e.engine_id for e in ENGINES}),30)
  self.assertTrue(all(e.lifecycle_status=="proposed" and e.implementation_status=="baseline_implemented" and e.execution_mode=="read_only" for e in ENGINES))
 def test_all_seven_domains_have_candidate_engines(self):
  for domain in DOMAINS-{"cross_domain"}:self.assertTrue(list_engines(domain=domain),domain)
 def test_unknown_domain_rejected(self):
  with self.assertRaises(ValueError):list_engines(domain="unknown")
 def test_safety_and_compliance_outputs_are_not_overclaimed(self):
  e=next(x for x in ENGINES if x.engine_id=="axis.engine.compliance-mapping")
  self.assertNotIn("VERIFIED",e.output_classes)
if __name__=="__main__":unittest.main()
