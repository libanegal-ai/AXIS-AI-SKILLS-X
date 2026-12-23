import io, json, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"finance_api"/"src"))
from http_wsgi import FinanceWSGIApplication
from finance_api import FinancePrincipal, FinanceAPIResponse
from postgres_context import PostgresTenantTransactions, PostgresIntegrationError

class FakeAPI:
 def dispatch(self,**kw):
  return FinanceAPIResponse(200,{"data":{"tenant_id":kw["principal"].tenant_id,"method":kw["method"]}},{"Content-Type":"application/json"})
class FakeCursor:
 def __init__(self,conn): self.conn=conn
 def execute(self,sql,args): self.conn.calls.append((sql,args))
 def close(self): pass
class FakeConn:
 def __init__(self): self.calls=[]; self.committed=False; self.rolled=False; self.closed=False
 def cursor(self): return FakeCursor(self)
 def commit(self): self.committed=True
 def rollback(self): self.rolled=True
 def close(self): self.closed=True

class WSGITests(unittest.TestCase):
 def setUp(self):
  self.app=FinanceWSGIApplication(api=FakeAPI(),authenticate=lambda tok,ten,rid:FinancePrincipal("actor1",ten,frozenset()))
 def call(self,method="GET",path="/v1/finance/operations/exceptions",headers=None,body=b"",query=""):
  env={"REQUEST_METHOD":method,"PATH_INFO":path,"QUERY_STRING":query,"CONTENT_LENGTH":str(len(body)),
       "wsgi.input":io.BytesIO(body),"HTTP_AUTHORIZATION":"Bearer testtoken","HTTP_X_TENANT_ID":"tenant1",
       "CONTENT_TYPE":"application/json"}
  env.update(headers or {}); got={}
  def start(status,h): got["status"]=status; got["headers"]=dict(h)
  data=b"".join(self.app(env,start)); got["body"]=json.loads(data); return got
 def test_authenticated_request_reaches_facade(self):
  r=self.call(); self.assertTrue(r["status"].startswith("200")); self.assertEqual(r["body"]["data"]["tenant_id"],"tenant1")
 def test_missing_bearer_rejected(self):
  r=self.call(headers={"HTTP_AUTHORIZATION":""}); self.assertTrue(r["status"].startswith("401"))
 def test_tenant_mismatch_rejected(self):
  app=FinanceWSGIApplication(api=FakeAPI(),authenticate=lambda t,ten,r:FinancePrincipal("a","other",frozenset()))
  env={"REQUEST_METHOD":"GET","PATH_INFO":"/","CONTENT_LENGTH":"0","wsgi.input":io.BytesIO(),
       "HTTP_AUTHORIZATION":"Bearer x","HTTP_X_TENANT_ID":"tenant1"}
  got={}; out=b"".join(app(env,lambda s,h:got.update(status=s)))
  self.assertTrue(got["status"].startswith("401"))
 def test_invalid_json_rejected(self):
  r=self.call("POST","/v1/finance/payouts/p1/approve",body=b"{")
  self.assertTrue(r["status"].startswith("400"))
 def test_body_size_limited(self):
  app=FinanceWSGIApplication(api=FakeAPI(),authenticate=lambda t,ten,r:FinancePrincipal("a",ten,frozenset()),max_body_bytes=2)
  env={"REQUEST_METHOD":"POST","PATH_INFO":"/","CONTENT_LENGTH":"3","wsgi.input":io.BytesIO(b"abc"),
       "HTTP_AUTHORIZATION":"Bearer x","HTTP_X_TENANT_ID":"tenant1","CONTENT_TYPE":"application/json"}
  got={}; b"".join(app(env,lambda s,h:got.update(status=s)))
  self.assertTrue(got["status"].startswith("413"))
 def test_method_limited(self):
  r=self.call("DELETE"); self.assertTrue(r["status"].startswith("405"))

class PostgresTests(unittest.TestCase):
 def setUp(self):
  self.conn=FakeConn()
  def signer(t,a,c): return {"axis.tenant_id":t,"axis.actor_id":a,"axis.context_id":c,
   "axis.context_key_id":"key1","axis.context_signature":"f"*64}
  self.tx=PostgresTenantTransactions(connection_factory=lambda:self.conn,signed_context=signer)
 def test_signed_context_set_transaction_locally_and_commit(self):
  with self.tx.transaction(tenant_id="tenant1",actor_id="actor1",context_id="ctx1") as conn:
   self.assertIs(conn,self.conn)
  self.assertEqual(len(self.conn.calls),5); self.assertTrue(self.conn.committed); self.assertTrue(self.conn.closed)
  self.assertTrue(all("set_config" in x[0] for x in self.conn.calls))
 def test_rollback_on_operation_error(self):
  with self.assertRaises(RuntimeError):
   with self.tx.transaction(tenant_id="tenant1",actor_id="actor1",context_id="ctx1"): raise RuntimeError("fail")
  self.assertTrue(self.conn.rolled); self.assertTrue(self.conn.closed)
 def test_incomplete_signed_context_rejected_before_connect(self):
  tx=PostgresTenantTransactions(connection_factory=lambda: (_ for _ in ()).throw(AssertionError()),signed_context=lambda *a:{})
  with self.assertRaises(PostgresIntegrationError):
   with tx.transaction(tenant_id="t",actor_id="a",context_id="c"): pass
 def test_context_binding_mismatch_rejected(self):
  tx=PostgresTenantTransactions(connection_factory=lambda:self.conn,signed_context=lambda t,a,c:{"axis.tenant_id":"evil","axis.actor_id":a,"axis.context_id":c,"axis.context_key_id":"k","axis.context_signature":"x"})
  with self.assertRaises(PostgresIntegrationError):
   with tx.transaction(tenant_id="t",actor_id="a",context_id="c"): pass

if __name__=="__main__": unittest.main()
