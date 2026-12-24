import sys,unittest
from pathlib import Path
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
from transaction_context import SignedContextTransactionFactory
from signed_context import SignedTenantContext
TENANT="123e4567-e89b-42d3-a456-426614174000";ACTOR="123e4567-e89b-42d3-a456-426614174001"
class Cursor:
 def __init__(self):self.calls=[]
 def execute(self,sql,args):self.calls.append((sql,args))
class Connection:
 def __init__(self):self.cur=Cursor()
 def cursor(self):return self.cur
class TransactionContextTests(unittest.TestCase):
 def test_signed_context_installed_inside_each_transaction(self):
  opened=[];conn=Connection()
  @contextmanager
  def base(*,tenant_id):
   opened.append(tenant_id);yield conn
  signer=SignedTenantContext(active_key_provider=lambda:("test-key",b"k"*32))
  factory=SignedContextTransactionFactory(base_transaction_factory=base,signer=signer,
   actor_resolver=lambda:ACTOR,context_id_factory=lambda:"request-context")
  with factory(tenant_id=TENANT) as actual:
   self.assertIs(actual,conn)
   self.assertEqual(len(conn.cur.calls),5)
   self.assertEqual(conn.cur.calls[0][1],("axis.tenant_id",TENANT))
   self.assertEqual(conn.cur.calls[1][1],("axis.actor_id",ACTOR))
  self.assertEqual(opened,[TENANT])
 def test_explicit_authenticated_actor_overrides_fallback_resolver(self):
  opened=[];conn=Connection()
  @contextmanager
  def base(*,tenant_id):
   opened.append(tenant_id);yield conn
  signer=SignedTenantContext(active_key_provider=lambda:("test-key",b"k"*32))
  factory=SignedContextTransactionFactory(base_transaction_factory=base,signer=signer,
   actor_resolver=lambda:ACTOR,context_id_factory=lambda:"request-context")
  with factory(tenant_id=TENANT,actor_id="123e4567-e89b-42d3-a456-426614174099") as actual:
   self.assertIs(actual,conn)
   self.assertEqual(conn.cur.calls[1][1],("axis.actor_id","123e4567-e89b-42d3-a456-426614174099"))
 def test_actor_resolution_failure_prevents_database_open(self):
  opened=[]
  @contextmanager
  def base(*,tenant_id):
   opened.append(tenant_id);yield Connection()
  signer=SignedTenantContext(active_key_provider=lambda:("test-key",b"k"*32))
  factory=SignedContextTransactionFactory(base_transaction_factory=base,signer=signer,actor_resolver=lambda:None)
  with self.assertRaises(Exception):
   with factory(tenant_id=TENANT):pass
  self.assertEqual(opened,[])
if __name__=="__main__":unittest.main()
