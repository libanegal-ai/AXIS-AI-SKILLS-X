import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from finance_ops import (FinanceOperationsService,FinanceOpsError,PayoutCase,ReconciliationCase,
                         SettlementEvidence,PayoutEvidence)
class Store:
 def __init__(self):
  self.payout=PayoutCase("t1","po1","pub1",5000,"USD","requested","maker0")
  self.recon=ReconciliationCase("t1","rec1","provider1",4,0,"completed")
  self.state=None; self.audits=[]; self.balance=9000; self.eligible=True; self.commit=True
 def service(self):
  return FinanceOperationsService(authorize=lambda a,t,p:True,payout_get=lambda t,p:self.payout if (t,p)==("t1","po1") else None,
   reconciliation_get=lambda t,r:self.recon if (t,r)==("t1","rec1") else None,
   state_get=lambda t,p:self.state,publisher_balance=lambda t,p,c:self.balance,
   publisher_eligible=lambda t,p:self.eligible,verify_settlement_evidence=lambda e:True,
   verify_payout_evidence=lambda e:True,commit_transition_bundle=self.save)
 def save(self,s,a):
  if not self.commit:return False
  self.state=s; self.audits.append(a); return True
 def evidence(self): return SettlementEvidence("provider1","acct1","settle1",5000,"USD","a"*64,"2026-12-23T00:00:00Z")
 def payout_evidence(self): return PayoutEvidence("provider1","transfer1","po1",5000,"USD","b"*64,"2026-12-23T00:00:00Z")
 def approved(self):
  svc=self.service(); svc.approve_payout(tenant_id="t1",actor_id="checker1",payout_id="po1")
  return svc
class OpsTests(unittest.TestCase):
 def test_settlement_requires_matched_reconciliation(self):
  s=Store(); s.recon=ReconciliationCase("t1","rec1","provider1",3,1,"completed")
  with self.assertRaises(FinanceOpsError): s.service().confirm_provider_settlement(tenant_id="t1",actor_id="ops1",payout_id="po1",reconciliation_id="rec1",evidence=s.evidence())
 def test_settlement_evidence_verified_and_persisted(self):
  s=Store(); x=s.service().confirm_provider_settlement(tenant_id="t1",actor_id="ops1",payout_id="po1",reconciliation_id="rec1",evidence=s.evidence())
  self.assertTrue(x.settlement_confirmed); self.assertEqual(x.reconciliation_id,"rec1")
 def test_settlement_amount_mismatch(self):
  s=Store(); e=s.evidence(); e=SettlementEvidence(e.provider,e.provider_account_ref,e.settlement_reference,4999,e.currency,e.evidence_sha256,e.confirmed_at)
  with self.assertRaises(FinanceOpsError): s.service().confirm_provider_settlement(tenant_id="t1",actor_id="ops1",payout_id="po1",reconciliation_id="rec1",evidence=e)
 def test_settlement_verifier_failure(self):
  s=Store(); svc=s.service(); svc.verify_settlement_evidence=lambda e:False
  with self.assertRaises(FinanceOpsError): svc.confirm_provider_settlement(tenant_id="t1",actor_id="ops1",payout_id="po1",reconciliation_id="rec1",evidence=s.evidence())
 def test_requester_cannot_approve(self):
  s=Store()
  with self.assertRaises(FinanceOpsError): s.service().approve_payout(tenant_id="t1",actor_id="maker0",payout_id="po1")
 def test_insufficient_balance_blocks_approval(self):
  s=Store(); s.balance=100
  with self.assertRaises(FinanceOpsError): s.service().approve_payout(tenant_id="t1",actor_id="checker1",payout_id="po1")
 def test_ineligible_publisher_blocks_approval(self):
  s=Store(); s.eligible=False
  with self.assertRaises(FinanceOpsError): s.service().approve_payout(tenant_id="t1",actor_id="checker1",payout_id="po1")
 def test_checker_approval(self):
  s=Store(); x=s.service().approve_payout(tenant_id="t1",actor_id="checker1",payout_id="po1")
  self.assertEqual(x.approved_by,"checker1")
 def test_release_authoriser_must_be_third_actor(self):
  s=Store(); svc=s.approved()
  with self.assertRaises(FinanceOpsError): svc.authorize_payout_release(tenant_id="t1",actor_id="checker1",payout_id="po1")
  with self.assertRaises(FinanceOpsError): svc.authorize_payout_release(tenant_id="t1",actor_id="maker0",payout_id="po1")
 def test_balance_rechecked_at_release(self):
  s=Store(); svc=s.approved(); s.balance=100
  with self.assertRaises(FinanceOpsError): svc.authorize_payout_release(tenant_id="t1",actor_id="release1",payout_id="po1")
 def test_release_authorization_is_not_money_movement(self):
  s=Store(); x=s.approved().authorize_payout_release(tenant_id="t1",actor_id="release1",payout_id="po1")
  self.assertEqual(x.release_authorized_by,"release1"); self.assertFalse(x.payout_paid)
  self.assertFalse(s.audits[-1]["details"]["money_moved"])
 def test_paid_requires_authorized_release(self):
  s=Store()
  with self.assertRaises(FinanceOpsError): s.service().confirm_payout_paid(tenant_id="t1",actor_id="ops1",payout_id="po1",evidence=s.payout_evidence())
 def test_paid_requires_provider_confirmation(self):
  s=Store(); svc=s.approved(); svc.authorize_payout_release(tenant_id="t1",actor_id="release1",payout_id="po1")
  svc.verify_payout_evidence=lambda e:False
  with self.assertRaises(FinanceOpsError): svc.confirm_payout_paid(tenant_id="t1",actor_id="ops1",payout_id="po1",evidence=s.payout_evidence())
 def test_paid_confirmation(self):
  s=Store(); svc=s.approved(); svc.authorize_payout_release(tenant_id="t1",actor_id="release1",payout_id="po1")
  x=svc.confirm_payout_paid(tenant_id="t1",actor_id="ops1",payout_id="po1",evidence=s.payout_evidence())
  self.assertTrue(x.payout_paid); self.assertEqual(x.payout_evidence_sha256,"b"*64)
 def test_payout_evidence_wrong_amount(self):
  s=Store(); svc=s.approved(); svc.authorize_payout_release(tenant_id="t1",actor_id="release1",payout_id="po1")
  e=PayoutEvidence("provider1","transfer1","po1",4999,"USD","b"*64,"2026-12-23T00:00:00Z")
  with self.assertRaises(FinanceOpsError): svc.confirm_payout_paid(tenant_id="t1",actor_id="ops1",payout_id="po1",evidence=e)
 def test_failed_atomic_audit_commit(self):
  s=Store(); s.commit=False
  with self.assertRaises(FinanceOpsError): s.service().approve_payout(tenant_id="t1",actor_id="checker1",payout_id="po1")
 def test_tenant_scope_is_enforced(self):
  s=Store()
  with self.assertRaises(FinanceOpsError): s.service().approve_payout(tenant_id="t2",actor_id="checker1",payout_id="po1")
if __name__=="__main__": unittest.main()
