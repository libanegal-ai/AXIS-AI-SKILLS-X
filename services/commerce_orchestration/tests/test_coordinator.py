import hashlib,hmac,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ("services/payments/src","services/finance/src","services/commerce_orchestration/src"):sys.path.insert(0,str(ROOT/p))
from coordinator import PaymentFinanceCoordinator,CommerceOrchestrationError
from finance import StatementLine,validate_journal
from payments import VerifiedProviderEvent,LedgerEntry
SECRET=b"x"*32
def signed(data,ts=1000):
 raw=json.dumps({"id":"evt-1","type":"payment.succeeded","data":data},sort_keys=True,separators=(",",":")).encode()
 return raw,"t=%d,v1=%s"%(ts,hmac.new(SECRET,str(ts).encode()+b"."+raw,hashlib.sha256).hexdigest())
class Harness:
 def __init__(self):self.events={};self.bundles=[];self.recons={}
 def coordinator(self,commit=True):
  return PaymentFinanceCoordinator(webhook_secrets={"demo":SECRET},event_get=lambda p,e:self.events.get((p,e)),
   commit_payment_finance_bundle=self.commit_bundle if commit else lambda *a:False,
   subscription_get=lambda *a:None,commit_subscription_bundle=lambda *a:True,
   publisher_balance=lambda *a:100000,publisher_eligible=lambda *a:True,commit_payout_bundle=lambda *a:True,
   journal_get=lambda *a:None,commit_journal_bundle=lambda *a:True,
   reconciliation_get=lambda t,r:self.recons.get((t,r)),commit_reconciliation_bundle=self.commit_recon)
 def commit_bundle(self,event,entries,journal,audit):
  self.bundles.append((event,entries,journal,audit));self.events[(event.provider,event.provider_event_id)]=event;return True
 def commit_recon(self,result,audit):self.recons[(result.tenant_id,result.reconciliation_id)]=result;return True
class CoordinatorTests(unittest.TestCase):
 def test_provider_payment_posts_balanced_finance_journal_atomically(self):
  h=Harness();c=h.coordinator();raw,sig=signed({"tenant_id":"tenant-a","transaction_id":"txn-1","amount_minor":5000,"currency":"USD"})
  event,created=c.ingest_provider_webhook(provider="demo",raw_body=raw,signature_header=sig,now=1000)
  self.assertTrue(created);self.assertEqual(len(h.bundles),1)
  _,entries,journal,audit=h.bundles[0]
  self.assertTrue(validate_journal(journal.lines));self.assertEqual(journal.tenant_id,"tenant-a")
  self.assertEqual(audit["event"],"commerce.payment_finance.atomic_post")
 def test_duplicate_webhook_does_not_post_twice(self):
  h=Harness();c=h.coordinator();raw,sig=signed({"tenant_id":"tenant-a","transaction_id":"txn-1","amount_minor":5000,"currency":"USD"})
  c.ingest_provider_webhook(provider="demo",raw_body=raw,signature_header=sig,now=1000)
  self.assertFalse(c.ingest_provider_webhook(provider="demo",raw_body=raw,signature_header=sig,now=1000)[1])
  self.assertEqual(len(h.bundles),1)
 def test_atomic_bundle_failure_never_claims_success(self):
  h=Harness();c=h.coordinator(commit=False);raw,sig=signed({"tenant_id":"tenant-a","transaction_id":"txn-1","amount_minor":5000,"currency":"USD"})
  with self.assertRaises(CommerceOrchestrationError):c.ingest_provider_webhook(provider="demo",raw_body=raw,signature_header=sig,now=1000)
 def test_cross_tenant_entries_rejected(self):
  h=Harness();c=h.coordinator()
  event=VerifiedProviderEvent("demo","evt-2","payment.succeeded","a"*64,1000,{})
  entries=(LedgerEntry("tenant-a","txn","cash","debit",10,"USD","payment"),LedgerEntry("tenant-b","txn","receivable","credit",10,"USD","payment"))
  with self.assertRaises(CommerceOrchestrationError):c._commit_event(event,entries,{})
  self.assertEqual(len(h.bundles),0)
 def test_provider_statement_reconciliation(self):
  h=Harness();c=h.coordinator()
  row=StatementLine("demo","acct","provider-tx","txn-1",5000,"USD","credit")
  result,created=c.reconcile_provider_statement(tenant_id="tenant-a",reconciliation_id="rec-1",provider="demo",statement_lines=[row],expected_lines=[row])
  self.assertTrue(created);self.assertEqual(result.matched_count,1);self.assertEqual(result.exception_count,0)
if __name__=="__main__":unittest.main()
