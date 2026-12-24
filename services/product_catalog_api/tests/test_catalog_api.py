import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/product_catalog_api/src"))
from catalog_api import TenantCatalogAPI
class Store:
 def list_assets(self,**kwargs):return [{"asset_ref":"A1"}]
 def list_versions(self,**kwargs):return [{"skill_id":"axis.demo"}]
 def list_evidence(self,**kwargs):return [{"evidence_id":"e1"}]
class CatalogAPITests(unittest.TestCase):
 def test_asset_list_requires_server_granted_permission(self):
  api=TenantCatalogAPI(store=Store(),permission="assets:read",resource_name="assets")
  principal={"tenant_id":"t","actor_id":"a","scopes":["assets:read"]}
  self.assertEqual(api.handle(principal=principal,query={})["status"],200)
  self.assertEqual(api.handle(principal={**principal,"scopes":[]} ,query={})["status"],403)
 def test_skill_list_is_read_only_and_bounded(self):
  api=TenantCatalogAPI(store=Store(),permission="skills:catalogue:read",resource_name="skills")
  p={"tenant_id":"t","actor_id":"a","permissions":["skills:catalogue:read"]}
  self.assertEqual(api.handle(principal=p,query={"limit":"25"})["body"]["items"][0]["skill_id"],"axis.demo")
  self.assertEqual(api.handle(principal=p,query={"limit":"999"})["status"],400)
 def test_evidence_list_requires_evidence_permission(self):
  api=TenantCatalogAPI(store=Store(),permission="evidence:read",resource_name="evidence")
  p={"tenant_id":"t","actor_id":"a","permissions":["evidence:read"]}
  self.assertEqual(api.handle(principal=p,query={})["body"]["items"][0]["evidence_id"],"e1")
  self.assertEqual(api.handle(principal={**p,"permissions":[]} ,query={})["status"],403)
 def test_missing_identity_denied(self):
  api=TenantCatalogAPI(store=Store(),permission="assets:read",resource_name="assets")
  self.assertEqual(api.handle(principal={},query={})["status"],403)
if __name__=="__main__":unittest.main()
