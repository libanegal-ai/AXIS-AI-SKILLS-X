import sys,unittest,uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from postgres_repository import PostgresBatteryRepository,BatteryRepositoryError
TENANT=str(uuid.uuid4())
class Cursor:
 def __init__(self,c): self.c=c; self.row=("ev-1",); self.rows=[]
 def execute(self,sql,args): self.c.calls.append((sql,args))
 def fetchone(self): return self.row
 def fetchall(self): return self.rows
 def close(self): pass
class Conn:
 def __init__(self): self.calls=[]; self.committed=False; self.rolled=False
 def cursor(self): return Cursor(self)
class Tx:
 def __init__(self,c): self.c=c
 def __enter__(self): return self.c
 def __exit__(self,t,v,b): self.c.rolled=bool(t); self.c.committed=not bool(t); return False
class Tests(unittest.TestCase):
 def setUp(self):
  self.conn=Conn(); self.events=[]
  self.repo=PostgresBatteryRepository(transaction_for_tenant=lambda *,tenant_id,actor_id=None:Tx(self.conn),audit_append=lambda c,t,a,e:self.events.append((c,t,a,e)))
 def test_passport_write_is_tenant_scoped_and_audited(self):
  self.assertEqual(self.repo.passport_put(TENANT,"actor-1","asset-1",{"identity_state":"provisional"}),"ev-1")
  sql,args=self.conn.calls[0]; self.assertIn("tenant_id",sql); self.assertEqual(args[0],TENANT); self.assertEqual(len(self.events),1)
 def test_evidence_requires_sha256_and_persists_metadata_only(self):
  with self.assertRaises(BatteryRepositoryError):
   self.repo.evidence_register(TENANT,"actor-1",evidence_ref="ev-1",asset_ref="asset-1",evidence_type="test",source_ref="src-1",object_key="blob-1",sha256="bad",provenance={})
  self.assertEqual(self.conn.calls,[])
 def test_evidence_insert_uses_opaque_object_key_and_digest(self):
  out=self.repo.evidence_register(TENANT,"actor-1",evidence_ref="ev-1",asset_ref="asset-1",evidence_type="test",source_ref="src-1",object_key="blob-1",sha256="a"*64,provenance={"captured_by":"declared"})
  self.assertEqual(out,"ev-1"); self.assertIn("object_key",self.conn.calls[0][0]); self.assertEqual(len(self.events),1)
 def test_skill_run_is_insert_only_and_audited(self):
  out=self.repo.skill_run_record(TENANT,"actor-1",run_id=str(uuid.uuid4()),request_id="req-1",asset_ref="asset-1",skill_id="AX-BAT-04",status="completed",output_state="HUMAN_REVIEW_REQUIRED",result_payload={"verification_state":"not_verified"},evidence_refs=["ev-1"])
  self.assertEqual(out,"ev-1"); self.assertIn("result_payload",self.conn.calls[0][0]); self.assertEqual(len(self.events),1)
 def test_regulatory_records_default_to_review(self):
  self.repo.regulatory_obligation_put(TENANT,"actor-1",obligation_id="uk-gb-battery-001-v1",jurisdiction="UK-GB",source_ref="official-register-ref",title="Example obligation",applicability="requires legal assessment",effective_from=None)
  args=self.conn.calls[0][1]; self.assertEqual(args[7],"legal_review"); self.assertEqual(args[8],"requires_review")
 def test_invalid_tenant_rejected_before_db_access(self):
  with self.assertRaises(BatteryRepositoryError): self.repo.passport_get("not-a-uuid","asset-1")
  self.assertEqual(self.conn.calls,[])
if __name__=="__main__": unittest.main()
