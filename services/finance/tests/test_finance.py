import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from finance import (FinancePolicyError,FinancialAccountingService,JournalLine,StatementLine,
                     build_capture_journal,build_settlement_journal,reverse_journal,validate_journal)
class Store:
 def __init__(self): self.journals={}; self.recons={}; self.audits=[]
 def service(self):
  return FinancialAccountingService(journal_get=lambda t,i:self.journals.get((t,i)),
   commit_journal_bundle=self.cj,reconciliation_get=lambda t,i:self.recons.get((t,i)),
   commit_reconciliation_bundle=self.cr)
 def cj(self,j,a): self.journals[(j.tenant_id,j.journal_id)]=j; self.audits.append(a); return True
 def cr(self,r,a): self.recons[(r.tenant_id,r.reconciliation_id)]=r; self.audits.append(a); return True
def row(ref,tx,amount,provider="demo",currency="USD",direction="credit"):
 return StatementLine(provider,"acct1",ref,tx,amount,currency,direction)
class FinanceTests(unittest.TestCase):
 def test_capture_journal_balanced(self):
  self.assertTrue(validate_journal(build_capture_journal(gross_minor=10000,tax_minor=1000,processor_fee_minor=300,publisher_share_bps=8000,currency="USD")))
 def test_capture_split_uses_net_after_tax_fee(self):
  lines=build_capture_journal(gross_minor=10000,tax_minor=1000,processor_fee_minor=300,publisher_share_bps=8000,currency="USD")
  amounts={x.account_code:x.amount_minor for x in lines}
  self.assertEqual(amounts["publisher_payable"],6960); self.assertEqual(amounts["platform_revenue"],1740)
 def test_settlement_balanced(self):
  self.assertTrue(validate_journal(build_settlement_journal(gross_minor=10000,processor_fee_minor=300,currency="USD")))
 def test_invalid_fee_rejected(self):
  with self.assertRaises(FinancePolicyError): build_capture_journal(gross_minor=100,tax_minor=90,processor_fee_minor=20,publisher_share_bps=8000,currency="USD")
 def test_unbalanced_journal_rejected(self):
  self.assertFalse(validate_journal([JournalLine("cash","debit",10,"USD"),JournalLine("sales","credit",9,"USD")]))
 def test_multicurrency_balanced_per_currency(self):
  self.assertFalse(validate_journal([JournalLine("cash","debit",10,"USD"),JournalLine("sales","credit",10,"EUR")]))
 def test_post_and_idempotent_replay(self):
  s=Store(); svc=s.service(); lines=build_settlement_journal(gross_minor=1000,processor_fee_minor=30,currency="USD")
  _,created=svc.post_journal(tenant_id="t1",journal_id="j1",source_type="settlement",source_id="tx1",lines=lines)
  _,again=svc.post_journal(tenant_id="t1",journal_id="j1",source_type="settlement",source_id="tx1",lines=lines)
  self.assertTrue(created); self.assertFalse(again); self.assertEqual(len(s.audits),1)
 def test_journal_id_conflict(self):
  svc=Store().service(); lines=build_settlement_journal(gross_minor=1000,processor_fee_minor=30,currency="USD")
  svc.post_journal(tenant_id="t1",journal_id="j1",source_type="settlement",source_id="tx1",lines=lines)
  with self.assertRaises(FinancePolicyError): svc.post_journal(tenant_id="t1",journal_id="j1",source_type="settlement",source_id="tx2",lines=lines)
 def test_reversal_is_balanced(self):
  s=Store(); svc=s.service(); lines=build_settlement_journal(gross_minor=1000,processor_fee_minor=30,currency="USD")
  j,_=svc.post_journal(tenant_id="t1",journal_id="j1",source_type="settlement",source_id="tx1",lines=lines)
  rev=reverse_journal(j,new_journal_id="j2",source_id="refund1")
  self.assertTrue(validate_journal(rev.lines)); self.assertEqual(rev.lines[0].direction,"credit")
 def test_reconciliation_matched(self):
  s=Store(); result,_=s.service().reconcile(tenant_id="t1",reconciliation_id="r1",provider="demo",
   statement_lines=[row("p1","tx1",970)],expected_lines=[row("p1","tx1",970)])
  self.assertEqual(result.matched_count,1); self.assertEqual(result.exception_count,0)
 def test_reconciliation_variance_and_unmatched(self):
  s=Store(); result,_=s.service().reconcile(tenant_id="t1",reconciliation_id="r1",provider="demo",
   statement_lines=[row("p1","tx1",960),row("p2","tx2",50)],
   expected_lines=[row("p1","tx1",970),row("p3","tx3",25)])
  self.assertEqual(result.matched_count,0); self.assertEqual(result.exception_count,3)
  self.assertEqual({x.status for x in result.items},{"amount_mismatch","provider_only","ledger_only"})
 def test_reconciliation_idempotent(self):
  s=Store(); svc=s.service(); args=dict(tenant_id="t1",reconciliation_id="r1",provider="demo",
   statement_lines=[row("p1","tx1",970)],expected_lines=[row("p1","tx1",970)])
  self.assertTrue(svc.reconcile(**args)[1]); self.assertFalse(svc.reconcile(**args)[1])
 def test_duplicate_provider_ref_rejected(self):
  with self.assertRaises(FinancePolicyError): Store().service().reconcile(tenant_id="t1",reconciliation_id="r1",provider="demo",
   statement_lines=[row("p1","tx1",10),row("p1","tx2",20)],expected_lines=[])
 def test_provider_mismatch_rejected(self):
  with self.assertRaises(FinancePolicyError): Store().service().reconcile(tenant_id="t1",reconciliation_id="r1",provider="demo",
   statement_lines=[row("p1","tx1",10,provider="other")],expected_lines=[])
 def test_no_commit_no_success(self):
  s=Store(); svc=s.service(); svc.commit_journal_bundle=lambda j,a:False
  with self.assertRaises(FinancePolicyError): svc.post_journal(tenant_id="t1",journal_id="j1",source_type="sale",source_id="s1",lines=build_settlement_journal(gross_minor=100,processor_fee_minor=1,currency="USD"))
if __name__=="__main__": unittest.main()
