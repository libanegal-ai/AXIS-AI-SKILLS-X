import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ("services/finance/src","services/commerce_orchestration/src"):sys.path.insert(0,str(ROOT/p))
from payouts import PayoutSettlementCoordinator,PayoutSettlementError
from finance import validate_journal
class Harness:
 def __init__(self):self.records={};self.bundles=[]
 def service(self,verified=True,commit=True):
  payout={"tenant_id":"t1","payout_id":"p1","publisher_id":"pub1","amount_minor":5000,"currency":"USD","destination_ref":"bank-ref","status":"submitted"}
  return PayoutSettlementCoordinator(payout_get=lambda t,p:payout if (t,p)==("t1","p1") else None,
   settlement_get=lambda t,p:self.records.get((t,p)),
   receipt_verifier=lambda receipt,p:{**receipt,"verified":verified},
   commit_payout_finance_bundle=self.commit if commit else lambda *a:False)
 def commit(self,payout,record,journal,receipt,audit):
  self.records[(record["tenant_id"],record["payout_id"])]=record;self.bundles.append((payout,record,journal,receipt,audit));return True
class PayoutTests(unittest.TestCase):
 def receipt(self):return {"provider_transfer_ref":"transfer-1","provider_event_id":"evt-1","destination_ref":"bank-ref","amount_minor":5000,"currency":"USD"}
 def test_verified_payout_posts_balanced_journal_atomically(self):
  h=Harness();r,created=h.service().settle(tenant_id="t1",payout_id="p1",provider_receipt=self.receipt())
  self.assertTrue(created);self.assertEqual(r["status"],"settled");self.assertTrue(validate_journal(h.bundles[0][2].lines))
 def test_unverified_receipt_rejected(self):
  with self.assertRaises(PayoutSettlementError):Harness().service(verified=False).settle(tenant_id="t1",payout_id="p1",provider_receipt=self.receipt())
 def test_amount_mismatch_rejected(self):
  receipt=self.receipt();receipt["amount_minor"]=4999
  with self.assertRaises(PayoutSettlementError):Harness().service().settle(tenant_id="t1",payout_id="p1",provider_receipt=receipt)
 def test_wrong_tenant_rejected(self):
  with self.assertRaises(PayoutSettlementError):Harness().service().settle(tenant_id="t2",payout_id="p1",provider_receipt=self.receipt())
 def test_idempotent_replay(self):
  h=Harness();s=h.service();args=dict(tenant_id="t1",payout_id="p1",provider_receipt=self.receipt())
  self.assertTrue(s.settle(**args)[1]);self.assertFalse(s.settle(**args)[1]);self.assertEqual(len(h.bundles),1)
 def test_failed_atomic_commit_not_settled(self):
  with self.assertRaises(PayoutSettlementError):Harness().service(commit=False).settle(tenant_id="t1",payout_id="p1",provider_receipt=self.receipt())
if __name__=="__main__":unittest.main()
