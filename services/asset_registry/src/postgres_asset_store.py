"""Tenant-scoped read/write adapter for immutable AXIS universal asset identity."""
from __future__ import annotations
import hashlib,json,re,uuid
from typing import Callable

DOMAINS={"road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"}
REF=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
TYPE=re.compile(r"^[a-z][a-z0-9._-]{1,63}$")

class AssetRegistryError(ValueError): pass

class PostgresAssetStore:
 def __init__(self,*,transaction_factory:Callable):
  if not callable(transaction_factory): raise AssetRegistryError("trusted signed tenant transaction factory required")
  self.tx=transaction_factory

 @staticmethod
 def _tenant(value):
  try:return str(uuid.UUID(value))
  except (ValueError,TypeError,AttributeError):raise AssetRegistryError("authenticated tenant UUID required") from None

 def register(self,*,tenant_id,actor_id,asset_ref,mobility_domain,asset_type,identity_record):
  tenant=self._tenant(tenant_id)
  try:actor=str(uuid.UUID(actor_id))
  except (ValueError,TypeError,AttributeError):raise AssetRegistryError("authenticated actor UUID required") from None
  if not isinstance(asset_ref,str) or not REF.fullmatch(asset_ref):raise AssetRegistryError("invalid asset_ref")
  if mobility_domain not in DOMAINS:raise AssetRegistryError("unsupported mobility_domain")
  if not isinstance(asset_type,str) or not TYPE.fullmatch(asset_type):raise AssetRegistryError("invalid asset_type")
  if not isinstance(identity_record,dict):raise AssetRegistryError("identity_record must be an object")
  try:payload=json.dumps(identity_record,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
  except (TypeError,ValueError):raise AssetRegistryError("identity_record must be finite JSON") from None
  digest=hashlib.sha256(payload.encode()).hexdigest()
  with self.tx(tenant_id=tenant) as conn:
   cur=conn.cursor()
   try:
    cur.execute("""INSERT INTO axis_universal_assets
      (tenant_id,asset_ref,mobility_domain,asset_type,identity_record,record_sha256,created_by)
      VALUES(%s,%s,%s,%s,%s::jsonb,%s,%s) ON CONFLICT(tenant_id,asset_ref) DO NOTHING
      RETURNING asset_ref""",(tenant,asset_ref,mobility_domain,asset_type,payload,digest,actor))
    inserted=cur.fetchone()
    if inserted:return {"created":True,"idempotent_replay":False,"asset_ref":asset_ref,"record_sha256":digest}
    cur.execute("""SELECT mobility_domain,asset_type,identity_record,record_sha256
      FROM axis_universal_assets WHERE tenant_id=%s AND asset_ref=%s""",(tenant,asset_ref))
    row=cur.fetchone()
    if not row or row[0]!=mobility_domain or row[1]!=asset_type or str(row[3]).strip()!=digest:
     raise AssetRegistryError("asset_ref already exists with different immutable identity")
    return {"created":True,"idempotent_replay":True,"asset_ref":asset_ref,"record_sha256":digest}
   finally:cur.close()

 def list_assets(self,*,tenant_id,mobility_domain=None,limit=50,offset=0):
  tenant=self._tenant(tenant_id)
  if mobility_domain is not None and mobility_domain not in DOMAINS:raise AssetRegistryError("unsupported mobility_domain")
  if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=100:raise AssetRegistryError("limit must be 1..100")
  if isinstance(offset,bool) or not isinstance(offset,int) or not 0<=offset<=100000:raise AssetRegistryError("offset must be 0..100000")
  with self.tx(tenant_id=tenant) as conn:
   cur=conn.cursor()
   try:
    cur.execute("""SELECT asset_ref,mobility_domain,asset_type,identity_record,record_sha256,created_at
      FROM axis_universal_assets WHERE tenant_id=%s AND (%s IS NULL OR mobility_domain=%s)
      ORDER BY created_at DESC,asset_ref LIMIT %s OFFSET %s""",(tenant,mobility_domain,mobility_domain,limit,offset))
    rows=cur.fetchall()
    return [{"asset_ref":r[0],"mobility_domain":r[1],"asset_type":r[2],
      "identity_record":json.loads(r[3]) if isinstance(r[3],str) else r[3],
      "record_sha256":str(r[4]).strip(),"created_at":r[5].isoformat() if hasattr(r[5],"isoformat") else str(r[5])} for r in rows]
   finally:cur.close()
