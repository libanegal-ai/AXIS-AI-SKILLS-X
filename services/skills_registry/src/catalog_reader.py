"""Tenant-scoped read-only Skills catalogue adapter."""
from __future__ import annotations
import json,uuid
class SkillCatalogError(ValueError):pass
class PostgresSkillCatalogReader:
 def __init__(self,*,transaction_factory):
  if not callable(transaction_factory):raise SkillCatalogError("trusted signed tenant transaction factory required")
  self.tx=transaction_factory
 def list_versions(self,*,tenant_id,limit=50,offset=0,lifecycle_status=None):
  try:tenant=str(uuid.UUID(tenant_id))
  except (ValueError,TypeError,AttributeError):raise SkillCatalogError("authenticated tenant UUID required") from None
  if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=100:raise SkillCatalogError("limit must be 1..100")
  if isinstance(offset,bool) or not isinstance(offset,int) or not 0<=offset<=100000:raise SkillCatalogError("offset must be 0..100000")
  allowed={"draft","under_review","approved_for_testing"}
  if lifecycle_status is not None and lifecycle_status not in allowed:raise SkillCatalogError("unsupported lifecycle filter")
  with self.tx(tenant_id=tenant) as conn:
   cur=conn.cursor()
   try:
    cur.execute("""SELECT skill_id,skill_version,manifest_version,manifest_json,manifest_sha256,
      package_sha256,source_commit,lifecycle_status,created_at
      FROM axis_skill_registry_versions WHERE tenant_id=%s AND (%s IS NULL OR lifecycle_status=%s)
      ORDER BY created_at DESC,skill_id,skill_version LIMIT %s OFFSET %s""",
      (tenant,lifecycle_status,lifecycle_status,limit,offset))
    rows=cur.fetchall()
    return [{"skill_id":r[0],"skill_version":r[1],"manifest_version":r[2],
      "manifest":json.loads(r[3]) if isinstance(r[3],str) else r[3],
      "manifest_sha256":str(r[4]).strip(),"package_sha256":str(r[5]).strip(),
      "source_commit":str(r[6]).strip(),"lifecycle_status":r[7],
      "created_at":r[8].isoformat() if hasattr(r[8],"isoformat") else str(r[8])} for r in rows]
   finally:cur.close()
