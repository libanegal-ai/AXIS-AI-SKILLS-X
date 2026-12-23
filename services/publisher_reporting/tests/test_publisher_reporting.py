import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from publisher_reporting import (LedgerActivity,PayoutActivity,PublisherFinanceReporting,ReportingPolicyError)
class ReportingTests(unittest.TestCase):
 def setUp(self):
  self.ledger=[
   LedgerActivity("t1","pub1","e1","publisher_gross","credit",10000,"USD","settled","2026-12-01T00:00:00Z"),
   LedgerActivity("t1","pub1","e2","publisher_payable","credit",8000,"USD","settled","2026-12-01T00:00:00Z"),
   LedgerActivity("t1","pub1","e3","publisher_payable","credit",1000,"USD","unsettled","2026-12-02T00:00:00Z"),
   LedgerActivity("t1","pub1","e4","publisher_payable","credit",500,"USD","reserved","2026-12-02T00:00:00Z"),
   LedgerActivity("t1","pub1","e5","publisher_refund","debit",300,"USD","settled","2026-12-03T00:00:00Z"),
   LedgerActivity("t1","pub1","e6","publisher_chargeback","debit",200,"USD","settled","2026-12-04T00:00:00Z")]
  self.payouts=[PayoutActivity("p1","pub1",2000,"USD","paid","2026-12-05T00:00:00Z","2026-12-06T00:00:00Z"),
   PayoutActivity("p2","pub1",1000,"USD","processing","2026-12-07T00:00:00Z")]
  self.audits=[]
  self.svc=PublisherFinanceReporting(authorize=lambda a,t,p:True,
   ledger_read=lambda t,p,c:self.ledger,payouts_read=lambda t,p,c:self.payouts,
   generated_at=lambda:"2026-12-23T00:00:00Z",commit_report_audit=lambda a:self.audits.append(a) or True)
 def test_earnings_summary(self):
  x=self.svc.earnings(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="USD")
  self.assertEqual(x.gross_earned_minor,10000); self.assertEqual(x.refunds_minor,300)
  self.assertEqual(x.chargebacks_minor,200); self.assertEqual(x.paid_out_minor,2000)
  self.assertEqual(x.pending_payout_minor,1000); self.assertEqual(x.unsettled_minor,1000)
  self.assertEqual(x.reserved_or_disputed_minor,500); self.assertEqual(x.available_balance_minor,4500)
 def test_authorization_denied(self):
  self.svc.authorize=lambda a,t,p:False
  with self.assertRaises(ReportingPolicyError): self.svc.earnings(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="USD")
 def test_cross_tenant_row_rejected(self):
  self.ledger.append(LedgerActivity("t2","pub1","e7","publisher_payable","credit",1,"USD","settled","x"))
  with self.assertRaises(ReportingPolicyError): self.svc.earnings(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="USD")
 def test_cross_publisher_row_rejected(self):
  self.ledger.append(LedgerActivity("t1","pub2","e7","publisher_payable","credit",1,"USD","settled","x"))
  with self.assertRaises(ReportingPolicyError): self.svc.earnings(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="USD")
 def test_unknown_status_fails_closed(self):
  self.ledger.append(LedgerActivity("t1","pub1","e7","publisher_payable","credit",1,"USD","mystery","x"))
  with self.assertRaises(ReportingPolicyError): self.svc.earnings(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="USD")
 def test_failed_audit_blocks_report(self):
  self.svc.commit_report_audit=lambda a:False
  with self.assertRaises(ReportingPolicyError): self.svc.earnings(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="USD")
 def test_payout_history_scoped(self):
  self.assertEqual(len(self.svc.payout_history(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="USD")),2)
 def test_payout_wrong_publisher_rejected(self):
  self.payouts.append(PayoutActivity("p3","pub2",100,"USD","paid","x"))
  with self.assertRaises(ReportingPolicyError): self.svc.payout_history(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="USD")
 def test_currency_validation(self):
  with self.assertRaises(ReportingPolicyError): self.svc.earnings(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="US")
 def test_audit_failure_on_history(self):
  self.svc.commit_report_audit=lambda a:False
  with self.assertRaises(ReportingPolicyError): self.svc.payout_history(tenant_id="t1",actor_id="a1",publisher_id="pub1",currency="USD")
if __name__=="__main__": unittest.main()
