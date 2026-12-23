"""Evidence Vault service: controlled quarantine, scanning and promotion via host adapters."""
from __future__ import annotations
import hashlib,re,uuid
from datetime import datetime,timezone
ALLOWED_TYPES={"application/pdf","application/json","text/csv","image/jpeg","image/png"}
class EvidenceVaultError(ValueError): pass
class EvidenceVault:
 def __init__(self,*,object_store,repository,scanner,audit_append,max_bytes=20*1024*1024):
  for name,obj in (("object_store",object_store),("repository",repository),("scanner",scanner),("audit_append",audit_append)):
   if obj is None: raise TypeError(name+" adapter required")
  if type(max_bytes)!=int or not 1<=max_bytes<=100*1024*1024: raise ValueError("invalid max_bytes")
  self.store=object_store; self.repo=repository; self.scanner=scanner; self.audit=audit_append; self.max_bytes=max_bytes
 def upload(self,*,context,asset_ref,evidence_ref,evidence_type,source_ref,content_type,data,provenance,permission_ref=None):
  context.validate()
  if "battery.evidence.upload" not in context.permissions: raise PermissionError("upload permission required")
  for name,value in (("asset_ref",asset_ref),("evidence_ref",evidence_ref),("evidence_type",evidence_type),("source_ref",source_ref)):
   if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}",value): raise EvidenceVaultError("invalid "+name)
  if content_type not in ALLOWED_TYPES: raise EvidenceVaultError("unsupported content type")
  if not isinstance(data,bytes) or not data: raise EvidenceVaultError("non-empty bytes required")
  if len(data)>self.max_bytes: raise EvidenceVaultError("evidence exceeds configured size limit")
  if not isinstance(provenance,dict): raise EvidenceVaultError("provenance object required")
  digest=hashlib.sha256(data).hexdigest()
  key="quarantine/"+context.tenant_id+"/"+asset_ref+"/"+str(uuid.uuid4())
  meta={"tenant_id":context.tenant_id,"asset_ref":asset_ref,"evidence_ref":evidence_ref,"sha256":digest,"content_type":content_type,"size_bytes":len(data)}
  stored=False; active_key=key
  try:
   self.store.put_quarantined(key,data,content_type,meta); stored=True
   verdict=self.scanner(key,content_type,len(data),digest)
   if verdict!="clean": raise EvidenceVaultError("evidence scan did not return clean; item not registered")
   final_key=self.store.promote_quarantined(key,context.tenant_id); active_key=final_key
   merged={**provenance,"vault":{"sha256":digest,"content_type":content_type,"size_bytes":len(data),"uploaded_at":datetime.now(timezone.utc).isoformat(),"scan_state":"clean"}}
   registered=self.repo.evidence_register(context.tenant_id,context.actor_id,evidence_ref=evidence_ref,asset_ref=asset_ref,evidence_type=evidence_type,source_ref=source_ref,object_key=final_key,sha256=digest,provenance=merged,permission_ref=permission_ref)
   self.audit({"event_type":"battery.evidence.vaulted","tenant_id":context.tenant_id,"actor_id":context.actor_id,"asset_ref":asset_ref,"evidence_ref":registered,"sha256":digest,"scan_state":"clean"})
   return {"evidence_ref":registered,"object_key":final_key,"sha256":digest,"size_bytes":len(data),"scan_state":"clean","verification_state":"not_verified"}
  except Exception:
   if stored:
    try: self.store.delete(active_key)
    except Exception: pass
   raise
