import sys,unittest,uuid,hmac,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
from signed_context import SignedTenantContext
from security import PolicyDenied
TENANT="123e4567-e89b-42d3-a456-426614174000";ACTOR="123e4567-e89b-42d3-a456-426614174001"
class Cursor:
 def __init__(self):self.calls=[]
 def execute(self,sql,args):self.calls.append((sql,args))
class SignedContextTests(unittest.TestCase):
 def setUp(self):self.secret=b"x"*32;self.signer=SignedTenantContext(active_key_provider=lambda:("key-v1",self.secret))
 def test_hmac_matches_postgres_material(self):
  c=self.signer.build(tenant_id=TENANT,actor_id=ACTOR,context_id="ctx-1")
  material=f"{TENANT}|{ACTOR}|ctx-1|key-v1".encode()
  self.assertEqual(c["axis.context_signature"],hmac.new(self.secret,material,hashlib.sha256).hexdigest())
 def test_rejects_non_uuid_tenant(self):
  with self.assertRaises(PolicyDenied):self.signer.build(tenant_id="tenant-a",actor_id=ACTOR)
 def test_rejects_short_key(self):
  s=SignedTenantContext(active_key_provider=lambda:("key",b"short"))
  with self.assertRaises(PolicyDenied):s.build(tenant_id=TENANT,actor_id=ACTOR)
 def test_applies_only_transaction_local_parameterized_settings(self):
  c=self.signer.build(tenant_id=TENANT,actor_id=ACTOR,context_id="ctx-1");cur=Cursor()
  SignedTenantContext.apply_transaction_local(cur,c)
  self.assertEqual(len(cur.calls),5)
  self.assertTrue(all("SELECT set_config(%s, %s, true)"==x[0] for x in cur.calls))
 def test_incomplete_context_rejected(self):
  with self.assertRaises(PolicyDenied):SignedTenantContext.apply_transaction_local(Cursor(),{})
if __name__=="__main__":unittest.main()
