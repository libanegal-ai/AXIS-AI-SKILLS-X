import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/skills_registry/src"))
sys.path.insert(0,str(ROOT/"services/mobility-domain-integration/src"))
from catalog import DOMAINS,load_catalog,build_package
from package_verifier import SkillPackageVerifier
SCHEMA=json.loads((ROOT/"standards/skill-manifest/skill-manifest.schema.json").read_text())

class MobilityDomainIntegrationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.records=load_catalog(ROOT,SCHEMA)
  cls.verifier=SkillPackageVerifier()
 def test_catalog_contains_all_42_domain_and_safety_skills(self):
  self.assertEqual(len(self.records),42)
  expected={d:3 for d in DOMAINS if d!="safety-security"}
  expected["safety-security"]=24
  self.assertEqual({d:sum(1 for x in self.records if x["domain"]==d) for d in DOMAINS},expected)
 def test_all_manifests_and_schema_refs_resolve(self):
  for item in self.records:
   self.assertEqual(item["lifecycle_status"],"draft")
   self.assertIn("type",item["schemas"]["inputSchema"])
   self.assertIn("type",item["schemas"]["outputSchema"])
   self.assertEqual(item["manifest"]["permissions"]["tenantIsolationRequired"],True)
   self.assertFalse(item["manifest"]["execution"]["networkAccess"])
 def test_all_packages_pass_offline_integrity_verifier(self):
  for item in self.records:
   built=build_package(ROOT,item["package_path"])
   verified=self.verifier.verify(built["package_bytes"],expected_package_sha256=built["package_sha256"],expected_manifest_sha256=built["manifest_sha256"])
   self.assertEqual(verified["integrity_status"],"PACKAGE_INTEGRITY_VERIFIED")
   self.assertFalse(verified["execution_performed"])
   self.assertEqual(verified["manifest"]["skill"]["id"],item["skill_id"])
 def test_builder_is_deterministic(self):
  for item in self.records:
   a=build_package(ROOT,item["package_path"]); b=build_package(ROOT,item["package_path"])
   self.assertEqual(a["package_sha256"],b["package_sha256"])
 def test_no_package_is_marked_published_or_commercial(self):
  for item in self.records:
   self.assertEqual(item["lifecycle_status"],"draft")
   self.assertFalse(item["manifest"]["licensing"]["commercialUseAllowed"])

if __name__=="__main__": unittest.main()
