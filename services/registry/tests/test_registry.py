import sys,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"registry"/"src"))
from registry import UniversalSkillsRegistry
from security import PolicyDenied

def manifest(status="draft",commercial=True,reviewed=True,tenant=None):
 m={"manifestVersion":"1.0.0","skill":{"id":"axis.mobility.health","name":"Battery Health","version":"1.2.0","summary":"Assess battery health","domain":"road_electric_mobility","category":"battery","tags":["battery","health"]},
 "publisher":{"publisherId":"axis-publisher","name":"Axis Publisher"},"interfaces":{"inputSchema":{"type":"object"},"outputSchema":{"type":"object"}},
 "execution":{"mode":"request_response","timeoutSeconds":30,"idempotency":True},"permissions":{"scopes":["skills.execute"],"dataClasses":["internal"]},
 "risk":{"classification":"moderate","humanApprovalRequired":False},"licensing":{"spdxExpression":"LicenseRef-AXIS-Pending","commercialUseAllowed":commercial,"thirdPartyMaterialsReviewed":reviewed},
 "lifecycle":{"status":status,"createdAt":"2026-12-23T00:00:00Z"}}
 if tenant:m["metadata"]={"tenantId":tenant}
 return m
class RegistryTests(unittest.TestCase):
 def setUp(self):
  self.store={};self.audit=[]
  self.r=UniversalSkillsRegistry(validate_manifest=lambda m:True,
   insert_immutable=lambda x:False if (x.skill_id,x.version) in self.store else not self.store.setdefault((x.skill_id,x.version),x),
   get_version=lambda s,v:self.store.get((s,v)),list_versions=lambda:list(self.store.values()),
   transition_record=lambda s,v,a,old,new:self.audit.append((s,v,a,old,new)) or True,
   publisher_authorized=lambda a,p,scope:a=="owner" and p=="axis-publisher",
   publication_evidence=lambda x:True)
 def register(self,m=None,visibility="public"):
  return self.r.register(manifest=m or manifest(),actor_id="owner",visibility=visibility)
 def test_register_immutable_draft(self):
  x=self.register();self.assertEqual(x.status,"draft");self.assertEqual(len(x.content_sha256),64)
 def test_duplicate_version_rejected(self):
  self.register()
  with self.assertRaises(PolicyDenied):self.register()
 def test_publisher_authorization(self):
  with self.assertRaises(PolicyDenied):self.r.register(manifest=manifest(),actor_id="intruder")
 def test_non_draft_registration_rejected(self):
  with self.assertRaises(PolicyDenied):self.register(manifest("published"))
 def test_schema_validation_required(self):
  self.r.validate_manifest=lambda m:False
  with self.assertRaises(PolicyDenied):self.register()
 def test_invalid_semver_rejected(self):
  m=manifest();m["skill"]["version"]="1.02.0"
  with self.assertRaises(PolicyDenied):self.register(m)
 def test_lifecycle_publish_requires_reviewed_rights(self):
  x=self.register(manifest(reviewed=False))
  self.r.transition_record=lambda *a:True
  with self.assertRaises(PolicyDenied):self.r.transition(skill_id=x.skill_id,version=x.version,target="under_review",actor_id="owner",reason="submit")
  # first transition to review then testing
 def test_publish_gate_and_transition(self):
  x=self.register();self.r.transition(skill_id=x.skill_id,version=x.version,target="under_review",actor_id="owner",reason="submit")
  self.store[(x.skill_id,x.version)]=type(x)(x.skill_id,x.version,x.publisher_id,x.content_sha256,x.manifest,"under_review",x.visibility)
  self.r.transition(skill_id=x.skill_id,version=x.version,target="approved_for_testing",actor_id="owner",reason="tests reviewed")
  cur=self.store[(x.skill_id,x.version)]
  self.store[(x.skill_id,x.version)]=type(cur)(cur.skill_id,cur.version,cur.publisher_id,cur.content_sha256,cur.manifest,"approved_for_testing",cur.visibility)
  pub=self.r.transition(skill_id=x.skill_id,version=x.version,target="published",actor_id="owner",reason="rights and evidence checked")
  self.assertEqual(pub.status,"published")
 def test_publish_rejects_unreviewed_third_party_rights(self):
  x=self.register(manifest(reviewed=False))
  self.store[(x.skill_id,x.version)]=type(x)(x.skill_id,x.version,x.publisher_id,x.content_sha256,x.manifest,"approved_for_testing",x.visibility)
  with self.assertRaises(PolicyDenied):self.r.transition(skill_id=x.skill_id,version=x.version,target="published",actor_id="owner",reason="publish")
 def test_published_only_discoverable(self):
  self.register();self.assertEqual(self.r.discover().total,0)
 def test_discovery_filters(self):
  x=self.register();self.store[(x.skill_id,x.version)]=type(x)(x.skill_id,x.version,x.publisher_id,x.content_sha256,x.manifest,"published",x.visibility)
  page=self.r.discover(query="battery",domain="road_electric_mobility",tags=["health"])
  self.assertEqual(page.total,1)
 def test_private_skill_hidden_without_tenant(self):
  x=self.register(manifest=manifest(tenant="tenant-a"),visibility="private")
  self.store[(x.skill_id,x.version)]=type(x)(x.skill_id,x.version,x.publisher_id,x.content_sha256,x.manifest,"published","private")
  self.assertEqual(self.r.discover().total,0);self.assertEqual(self.r.discover(tenant_id="tenant-a").total,1)
 def test_page_limit_and_cursor(self):
  with self.assertRaises(PolicyDenied):self.r.discover(limit=101)
 def test_audit_failure_fails_closed(self):
  self.r.transition_record=lambda *a:False
  with self.assertRaises(PolicyDenied):self.register()
if __name__=="__main__":unittest.main()
