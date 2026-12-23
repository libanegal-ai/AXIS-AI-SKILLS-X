import sys,unittest,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from evidence_vault import EvidenceVault,EvidenceVaultError
from dataclasses import dataclass
@dataclass(frozen=True)
class Ctx:
 tenant_id:str="tenant"
 actor_id:str="actor"
 permissions:frozenset=frozenset({"battery.evidence.upload"})
 request_id:str="req"
 def validate(self): pass
class Store:
 def __init__(self): self.items={}
 def put_quarantined(self,k,d,t,m): self.items[k]=(d,t,m)
 def promote_quarantined(self,k,tenant):\n  final="vault/"+tenant+"/"+k.split("/")[-1]; self.items[final]=self.items.pop(k); return final
 def delete(self,k): self.items.pop(k,None)
class Repo:
 def evidence_register(self,*a,**kw): self.kw=kw; return kw["evidence_ref"]
class Tests(unittest.TestCase):
 def setUp(self):
  self.s=Store(); self.r=Repo(); self.v=EvidenceVault(object_store=self.s,repository=self.r,scanner=lambda *a:"clean",audit_append=lambda e:None)
 def upload(self,**kw):
  args=dict(context=Ctx(),asset_ref="asset-1",evidence_ref="ev-1",evidence_type="test",source_ref="source-1",content_type="application/pdf",data=b"pdf-content",provenance={}); args.update(kw); return self.v.upload(**args)
 def test_upload_hashes_and_promotes(self):
  o=self.upload(); self.assertEqual(o["sha256"],hashlib.sha256(b"pdf-content").hexdigest()); self.assertEqual(o["scan_state"],"clean"); self.assertTrue(o["object_key"].startswith("vault/"))
 def test_scanner_rejects_and_quarantine_deleted(self):
  self.v.scanner=lambda *a:"infected"
  with self.assertRaises(EvidenceVaultError): self.upload()
  self.assertEqual(self.s.items,{})
 def test_no_scanner_clean_means_no_registration(self):
  self.v.scanner=lambda *a:"unavailable"
  with self.assertRaises(EvidenceVaultError): self.upload()
  self.assertFalse(hasattr(self.r,"kw"))
 def test_unsupported_type_and_oversize_rejected(self):
  with self.assertRaises(EvidenceVaultError): self.upload(content_type="application/x-executable")
  tiny=EvidenceVault(object_store=self.s,repository=self.r,scanner=lambda *a:"clean",audit_append=lambda e:None,max_bytes=2)
  with self.assertRaises(EvidenceVaultError): tiny.upload(context=Ctx(),asset_ref="a",evidence_ref="e",evidence_type="t",source_ref="s",content_type="application/pdf",data=b"123",provenance={})
 def test_permission_required(self):
  with self.assertRaises(PermissionError): self.upload(context=Ctx(permissions=frozenset()))
 def test_repository_failure_rolls_back_quarantine(self):
  self.r.evidence_register=lambda *a,**kw: (_ for _ in ()).throw(RuntimeError("db down"))
  with self.assertRaises(RuntimeError): self.upload()
  self.assertEqual(self.s.items,{})
if __name__=="__main__": unittest.main()
