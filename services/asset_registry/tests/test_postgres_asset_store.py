import sys,unittest,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/asset_registry/src"))
from postgres_asset_store import PostgresAssetStore,AssetRegistryError
TENANT="123e4567-e89b-42d3-a456-426614174000"
ACTOR="123e4567-e89b-42d3-a456-426614174001"
class Cursor:
 def __init__(self,conn):self.conn=conn;self.row=None
 def execute(self,sql,args):
  if "INSERT INTO axis_universal_assets" in sql:
   tenant,ref,domain,typ,identity,digest,actor=args
   k=(tenant,ref)
   if k in self.conn.rows:self.row=None
   else:self.conn.rows[k]=(domain,typ,identity,digest);self.row=(ref,)
  elif "SELECT mobility_domain" in sql:
   self.row=self.conn.rows.get((args[0],args[1]))
  elif "SELECT asset_ref" in sql:
   tenant,domain1,domain2,limit,offset=args
   vals=[(k[1],v[0],v[1],v[2],v[3],"2026-12-24") for k,v in self.conn.rows.items() if k[0]==tenant and (domain1 is None or v[0]==domain1)]
   self.rows=vals[offset:offset+limit]
 def fetchone(self):return self.row
 def fetchall(self):return getattr(self,"rows",[])
 def close(self):pass
class Conn:
 def __init__(self):self.rows={}
 def cursor(self):return Cursor(self)
class Factory:
 def __init__(self):self.conn=Conn()
 def __call__(self,*,tenant_id):
  from contextlib import nullcontext
  return nullcontext(self.conn)
class AssetStoreTests(unittest.TestCase):
 def setUp(self):self.factory=Factory();self.store=PostgresAssetStore(transaction_factory=self.factory)
 def test_register_and_idempotent_replay(self):
  args=dict(tenant_id=TENANT,actor_id=ACTOR,asset_ref="AX-001",mobility_domain="aviation",asset_type="aircraft",identity_record={"manufacturer":"Example"})
  first=self.store.register(**args);second=self.store.register(**args)
  self.assertTrue(first["created"]);self.assertFalse(first["idempotent_replay"]);self.assertTrue(second["idempotent_replay"])
 def test_conflicting_immutable_identity_rejected(self):
  base=dict(tenant_id=TENANT,actor_id=ACTOR,asset_ref="AX-001",mobility_domain="aviation",asset_type="aircraft",identity_record={"manufacturer":"A"})
  self.store.register(**base)
  with self.assertRaises(AssetRegistryError):self.store.register(**{**base,"identity_record":{"manufacturer":"B"}})
 def test_rejects_bad_domain_and_actor(self):
  with self.assertRaises(AssetRegistryError):self.store.register(tenant_id=TENANT,actor_id=ACTOR,asset_ref="AX-1",mobility_domain="space",asset_type="aircraft",identity_record={})
  with self.assertRaises(AssetRegistryError):self.store.register(tenant_id=TENANT,actor_id="not-uuid",asset_ref="AX-1",mobility_domain="aviation",asset_type="aircraft",identity_record={})
 def test_bounded_tenant_list(self):
  self.store.register(tenant_id=TENANT,actor_id=ACTOR,asset_ref="AX-001",mobility_domain="aviation",asset_type="aircraft",identity_record={"name":"test"})
  rows=self.store.list_assets(tenant_id=TENANT,mobility_domain="aviation",limit=10,offset=0)
  self.assertEqual(len(rows),1);self.assertEqual(rows[0]["asset_ref"],"AX-001")
  with self.assertRaises(AssetRegistryError):self.store.list_assets(tenant_id=TENANT,limit=1000)
if __name__=="__main__":unittest.main()
