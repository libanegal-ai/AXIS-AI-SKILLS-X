import sys,unittest
from pathlib import Path
from dataclasses import dataclass
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"marketplace"/"src"))
from commerce import MarketplaceCommerce,allocate_revenue
from security import PolicyDenied
@dataclass
class Skill:
 status:str="published"
 publisher_id:str="publisher-a"
 content_sha256:str="a"*64
 manifest:dict=None
class CommerceTests(unittest.TestCase):
 def setUp(self):
  self.skill=Skill(manifest={"licensing":{"spdxExpression":"MIT","commercialUseAllowed":True,"thirdPartyMaterialsReviewed":True}})
  self.listings={};self.usages={};self.audit=[];self.bundles=[]
  self.m=MarketplaceCommerce(registry_lookup=lambda s,v:self.skill,
   publisher_authorized=lambda a,p,scope:a=="owner" and p=="publisher-a",
   commit_listing_bundle=self.commit_listing_bundle,
   listing_get=lambda x:self.listings.get(x),
   commit_listing_status=self.commit_listing_status,
   entitlement_check=lambda t,a,s,v:True,
   usage_get=lambda t,e:self.usages.get((t,e)),
   commit_usage_bundle=self.commit_bundle,assess_charge=lambda t,a,l,g:{"tax_minor":10*(g//l.unit_amount_minor),"processor_fee_minor":5*(g//l.unit_amount_minor)},audit=lambda e:self.audit.append(e) or True,
   publisher_share_bps=8000)
 def commit_listing_bundle(self,x,event):
  if x.listing_id in self.listings:return False
  self.listings[x.listing_id]=x;self.audit.append(event);return True
 def commit_listing_status(self,x,event):
  if x.listing_id not in self.listings:return False
  self.listings[x.listing_id]=x;self.audit.append(event);return True
 def commit_bundle(self,c,a,e):
  k=(c.tenant_id,c.event_id)
  if k in self.usages:return False
  self.usages[k]=c;self.bundles.append((c,a,e));return True
 def listing(self,model="per_call",price=125):
  return self.m.create_listing(listing_id="list-001",skill_id="axis.skill.one",version="1.0.0",actor_id="owner",title="AXIS Skill",pricing_model=model,currency="USD",unit_amount_minor=price)
 def test_listing_creation(self):self.assertEqual(self.listing().status,"active")
 def test_reject_unpublished_skill(self):
  self.skill.status="draft"
  with self.assertRaises(PolicyDenied):self.listing()
 def test_reject_noncommercial_skill(self):
  self.skill.manifest["licensing"]["commercialUseAllowed"]=False
  with self.assertRaises(PolicyDenied):self.listing()
 def test_reject_unreviewed_rights(self):
  self.skill.manifest["licensing"]["thirdPartyMaterialsReviewed"]=False
  with self.assertRaises(PolicyDenied):self.listing()
 def test_publisher_authorization(self):
  self.m.publisher_authorized=lambda *a:False
  with self.assertRaises(PolicyDenied):self.listing()
 def test_duplicate_listing(self):
  self.listing()
  with self.assertRaises(PolicyDenied):self.listing()
 def test_revenue_split(self):
  x=allocate_revenue(gross_minor=10000,tax_minor=1000,processor_fee_minor=300,publisher_share_bps=8000,currency="USD")
  self.assertEqual((x.distributable_minor,x.publisher_minor,x.platform_minor),(8700,6960,1740))
 def test_usage_metering(self):
  self.listing();charge,allocation=self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=3)
  self.assertEqual(charge.gross_minor,375);self.assertEqual((charge.tax_minor,charge.processor_fee_minor),(30,15));self.assertEqual(allocation.distributable_minor,330)
 def test_usage_idempotent_replay(self):
  self.listing();a=self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=2)
  b=self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=2)
  self.assertEqual(a,b);self.assertEqual(len(self.bundles),1)
 def test_usage_idempotency_conflict(self):
  self.listing();self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=2)
  with self.assertRaises(PolicyDenied):self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=3)
 def test_charge_assessment_is_server_side_only(self):
  self.listing()
  with self.assertRaises(TypeError):
   self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=1,tax_minor=0)
 def test_charge_assessment_failure_blocks_usage(self):
  self.listing();self.m.assess_charge=lambda *a:{"tax_minor":-1,"processor_fee_minor":0}
  with self.assertRaises(PolicyDenied):
   self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=1)
 def test_charge_assessment_adapter_exception_fails_closed(self):
  self.listing()
  def fail(*args):raise RuntimeError("tax provider unavailable")
  self.m.assess_charge=fail
  with self.assertRaises(PolicyDenied):
   self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=1)
 def test_entitlement_required(self):
  self.listing();self.m.entitlement_check=lambda *a:False
  with self.assertRaises(PolicyDenied):self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=1)
 def test_subscription_not_per_call_metered(self):
  self.listing("subscription")
  with self.assertRaises(PolicyDenied):self.m.record_usage(event_id="evt-001",tenant_id="tenant-a",actor_id="user-a",listing_id="list-001",units=1)
 def test_pause_listing(self):
  self.listing();x=self.m.set_listing_status(listing_id="list-001",actor_id="owner",target="paused",reason="maintenance")
  self.assertEqual(x.status,"paused")
 def test_withdrawn_is_terminal(self):
  self.listing();self.m.set_listing_status(listing_id="list-001",actor_id="owner",target="withdrawn",reason="publisher request")
  with self.assertRaises(PolicyDenied):self.m.set_listing_status(listing_id="list-001",actor_id="owner",target="active",reason="restore")
 def test_audit_failure_blocks_listing(self):
  self.m.commit_listing_bundle=lambda *a:False
  with self.assertRaises(PolicyDenied):self.listing()
 def test_invalid_fee_allocation(self):
  with self.assertRaises(PolicyDenied):allocate_revenue(gross_minor=100,tax_minor=80,processor_fee_minor=30,publisher_share_bps=8000,currency="USD")
if __name__=="__main__":unittest.main()
