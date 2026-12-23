import sys, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/secure-runtime/src")); sys.path.insert(0,str(ROOT/"services/identity/src")); sys.path.insert(0,str(ROOT/"services/road_data_repository/src"))
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from postgres_repository import PostgresRoadDataRepository, RoadRepositoryError
TENANT=str(uuid.uuid4()); ACCOUNT=str(uuid.uuid4()); NOW=1766448000
class Cursor:
 def __init__(self,conn): self.conn=conn; self.row=None; self.rows=[]
 def execute(self,sql,args):
  self.conn.calls.append((sql,args))
  if "INSERT INTO axis_road_data_batches" in sql:
   if args[1] in self.conn.batches: self.row=None
   else: self.conn.batches[args[1]]=(args[2],args[3],args[6]); self.row=(args[1],)
  elif "SELECT asset_ref,purpose,payload_sha256 FROM axis_road_data_batches" in sql:
   b=self.conn.batches.get(args[1]); self.row=b
  elif "INSERT INTO axis_road_evidence_ledger" in sql:
   if args[1] in self.conn.evidence: self.row=None
   else: self.conn.evidence[args[1]]=(args[2],args[3],args[4],args[5],args[6]); self.row=(args[1],)
  elif "SELECT request_id,asset_ref,evidence_type,object_key,sha256" in sql: self.row=self.conn.evidence.get(args[1])
  else: self.row=None
 def fetchone(self): return self.row
 def fetchall(self): return self.rows
 def close(self): pass
class Conn:
 def __init__(self): self.calls=[]; self.batches={}; self.evidence={}
 def cursor(self): return Cursor(self)
class Harness:
 def __init__(self): self.conn=Conn(); self.audit_events=[]
 def tx(self,tenant):
  class Ctx:
   def __enter__(s): return self.conn
   def __exit__(s,*exc): return False
  return Ctx()
 def audit(self,conn,tenant,actor,event): self.audit_events.append(event)
class RepoTests(unittest.TestCase):
 def setUp(self):
  self.h=Harness(); self.repo=PostgresRoadDataRepository(transaction_for_tenant=self.h.tx,audit_append=self.h.audit)
  self.p=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),("road.data.persist","road.data.read"),NOW,True)
  self.batch={"request_id":"batch-1","tenant_id":TENANT,"asset_ref":"vehicle-1","purpose":"vehicle_intelligence","source":{"type":"fleet_export"},"permission":{"status":"caller_declared_granted"},"payload_sha256":"a"*64,"quality":{"received":1},"engine_version":"0.1.0","observations":[{"field":"odometer","canonical_value":"20","canonical_unit":"km"}]}
 def test_batch_persist_and_audit(self):
  out=self.repo.batch_put(principal=self.p,now=NOW,processed_batch=self.batch); self.assertTrue(out["persisted"]); self.assertFalse(out["idempotent_replay"]); self.assertEqual(len(self.h.audit_events),1)
 def test_batch_idempotent_retry(self):
  self.repo.batch_put(principal=self.p,now=NOW,processed_batch=self.batch); out=self.repo.batch_put(principal=self.p,now=NOW,processed_batch=self.batch); self.assertTrue(out["idempotent_replay"]); self.assertEqual(len(self.h.audit_events),1)
 def test_batch_conflict_rejected(self):
  self.repo.batch_put(principal=self.p,now=NOW,processed_batch=self.batch); changed={**self.batch,"payload_sha256":"b"*64}
  with self.assertRaises(RoadRepositoryError): self.repo.batch_put(principal=self.p,now=NOW,processed_batch=changed)
 def test_tenant_claim_mismatch_rejected(self):
  changed={**self.batch,"tenant_id":str(uuid.uuid4())}
  with self.assertRaises(RoadRepositoryError): self.repo.batch_put(principal=self.p,now=NOW,processed_batch=changed)
 def test_persist_permission_required(self):
  p=AuthenticatedPrincipal(ACCOUNT,TENANT,self.p.context,("tenant:viewer",),("road.data.read",),NOW,True)
  with self.assertRaises(PolicyDenied): self.repo.batch_put(principal=p,now=NOW,processed_batch=self.batch)
 def test_read_permission_required(self):
  p=AuthenticatedPrincipal(ACCOUNT,TENANT,self.p.context,("tenant:operator",),("road.data.persist",),NOW,True)
  with self.assertRaises(PolicyDenied): self.repo.batch_list(principal=p,now=NOW,asset_ref="vehicle-1")
 def test_limit_bounds(self):
  with self.assertRaises(RoadRepositoryError): self.repo.batch_list(principal=self.p,now=NOW,asset_ref="vehicle-1",limit=500)
 def test_evidence_metadata_append_and_retry(self):
  self.repo.batch_put(principal=self.p,now=NOW,processed_batch=self.batch)
  args=dict(principal=self.p,now=NOW,evidence_ref="ev-1",request_id="batch-1",asset_ref="vehicle-1",evidence_type="inspection_report",object_key="tenant/obj/1",sha256="c"*64,provenance={"source":"customer_upload"},permission_ref="perm-1")
  self.assertEqual(self.repo.evidence_register(**args),"ev-1"); self.assertEqual(self.repo.evidence_register(**args),"ev-1")
 def test_evidence_hash_validation(self):
  with self.assertRaises(RoadRepositoryError): self.repo.evidence_register(principal=self.p,now=NOW,evidence_ref="ev-1",request_id="batch-1",asset_ref="vehicle-1",evidence_type="report",object_key="obj1",sha256="bad",provenance={},permission_ref="perm-1")
if __name__=="__main__": unittest.main()
