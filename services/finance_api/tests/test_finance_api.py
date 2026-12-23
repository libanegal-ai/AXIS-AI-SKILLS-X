import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"finance_ops"/"src"))
from finance_api import UnifiedFinanceAPI,FinancePrincipal
class APItests(unittest.TestCase):
 def setUp(self):
  self.calls=[]
  def record(name):
   def fn(**kw): self.calls.append((name,kw)); return {"tenant_id":kw.get("tenant_id","tenant1"),"ok":True}
   return fn
  self.api=UnifiedFinanceAPI(earnings=record("earnings"),payout_history=record("history"),
   exception_queue=lambda t:[{"tenant_id":t,"case_id":"ex1"}],approve_payout=record("approve"),
   authorize_release=record("release"),confirm_settlement=record("settlement"),confirm_paid=record("paid"),audit_denial=lambda x:True)
  self.p=FinancePrincipal("actor1","tenant1",frozenset({"publisher.finance.read","finance.exceptions.read","finance.payout.approve","finance.payout.release","finance.settlement.confirm","finance.payout.confirm"}))
 def test_earnings_routes_to_existing_reporting(self):
  r=self.api.dispatch(principal=self.p,method="GET",path="/v1/finance/publishers/pub1/earnings",query={"currency":"GBP"})
  self.assertEqual(r.status,200); self.assertEqual(self.calls[0][1]["tenant_id"],"tenant1"); self.assertEqual(self.calls[0][1]["actor_id"],"actor1")
 def test_history_route(self):
  r=self.api.dispatch(principal=self.p,method="GET",path="/v1/finance/publishers/pub1/payouts")
  self.assertEqual(r.status,200); self.assertEqual(self.calls[0][0],"history")
 def test_exception_queue_tenant_scoped(self):
  r=self.api.dispatch(principal=self.p,method="GET",path="/v1/finance/operations/exceptions")
  self.assertEqual(r.status,200); self.assertEqual(r.body["data"][0]["tenant_id"],"tenant1")
 def test_cross_tenant_exception_row_fails_closed(self):
  self.api.exception_queue=lambda t:[{"tenant_id":"other","case_id":"x"}]
  self.assertEqual(self.api.dispatch(principal=self.p,method="GET",path="/v1/finance/operations/exceptions").status,400)
 def test_permission_denied(self):
  p=FinancePrincipal("actor1","tenant1",frozenset())
  self.assertEqual(self.api.dispatch(principal=p,method="GET",path="/v1/finance/operations/exceptions").status,403)
 def test_tenant_comes_from_principal_not_body(self):
  r=self.api.dispatch(principal=self.p,method="POST",path="/v1/finance/payouts/po1/approve",body={"tenant_id":"evil"})
  self.assertEqual(r.status,200); self.assertEqual(self.calls[0][1]["tenant_id"],"tenant1")
 def test_approve_route(self):
  self.assertEqual(self.api.dispatch(principal=self.p,method="POST",path="/v1/finance/payouts/po1/approve").status,200)
  self.assertEqual(self.calls[0][0],"approve")
 def test_release_route(self):
  self.assertEqual(self.api.dispatch(principal=self.p,method="POST",path="/v1/finance/payouts/po1/authorize-release").status,200)
  self.assertEqual(self.calls[0][0],"release")
 def test_currency_validation(self):
  self.assertEqual(self.api.dispatch(principal=self.p,method="GET",path="/v1/finance/publishers/pub1/earnings",query={"currency":"bad"}).status,400)
 def test_unknown_route(self):
  self.assertEqual(self.api.dispatch(principal=self.p,method="GET",path="/v1/finance/not-real").status,404)
 def test_request_id_validation(self):
  self.assertEqual(self.api.dispatch(principal=self.p,method="GET",path="/v1/finance/operations/exceptions",request_id="bad id").status,400)
if __name__=="__main__": unittest.main()
