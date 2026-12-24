import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ("services/marketplace/src","services/finance/src","services/commerce_orchestration/src"):sys.path.insert(0,str(ROOT/p))
from marketplace import MarketplaceFinanceBridge,MarketplaceFinanceError
from commerce import Listing
from finance import validate_journal
class Harness:
 def __init__(self):self.listings={};self.usage={};self.bundles=[]
 def bridge(self,commit=True):
  listing=Listing("listing-1","skill-1","1.0.0","publisher-1","Battery diagnostics","per_call","USD",100,"active","a"*64)
  registry={"status":"published","publisher_id":"publisher-1","content_sha256":"a"*64,"manifest":{"licensing":{"commercialUseAllowed":True,"spdxExpression":"MIT","thirdPartyMaterialsReviewed":True}}}
  return MarketplaceFinanceBridge(registry_lookup=lambda *a:registry,publisher_authorized=lambda *a:True,
   commit_listing_bundle=lambda *a:True,listing_get=lambda x:listing,commit_listing_status=lambda *a:True,
   entitlement_check=lambda *a:True,usage_get=lambda t,e:self.usage.get((t,e)),
   assess_charge=lambda t,a,l,g:{"tax_minor":10,"processor_fee_minor":5},
   audit=lambda x:True,commit_usage_finance_bundle=self.commit if commit else lambda *a:False)
 def commit(self,charge,allocation,journal,audit):
  self.usage[(charge.tenant_id,charge.event_id)]=charge;self.bundles.append((charge,allocation,journal,audit));return True
class MarketplaceFinanceTests(unittest.TestCase):
 def test_usage_posts_publisher_platform_tax_and_fee_journal_atomically(self):
  h=Harness();bridge=h.bridge()
  charge,allocation=bridge.record_usage(event_id="evt-1",tenant_id="tenant-1",actor_id="actor-1",listing_id="listing-1",units=2)
  self.assertEqual(charge.gross_minor,200);self.assertEqual(allocation.distributable_minor,165)
  journal=h.bundles[0][2];self.assertTrue(validate_journal(journal.lines))
  accounts={x.account_code:x.amount_minor for x in journal.lines}
  self.assertEqual(accounts["publisher_payable"],132);self.assertEqual(accounts["platform_revenue"],33)
  self.assertEqual(accounts["tax_payable"],10);self.assertEqual(accounts["processor_fee_payable"],5)
 def test_duplicate_usage_does_not_post_finance_twice(self):
  h=Harness();b=h.bridge();args=dict(event_id="evt-1",tenant_id="tenant-1",actor_id="actor-1",listing_id="listing-1",units=2)
  b.record_usage(**args);b.record_usage(**args);self.assertEqual(len(h.bundles),1)
 def test_finance_commit_failure_blocks_usage_success(self):
  with self.assertRaises(MarketplaceFinanceError):Harness().bridge(commit=False).record_usage(event_id="evt-1",tenant_id="tenant-1",actor_id="actor-1",listing_id="listing-1",units=2)
if __name__=="__main__":unittest.main()
