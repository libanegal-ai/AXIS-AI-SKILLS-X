"""Tenant-scoped read-only execution evidence reader."""
from __future__ import annotations
import json,uuid
class EvidenceReaderError(ValueError):pass
class PostgresEvidenceReader:
 def __init__(self,*,transaction_factory):
  if not callable(transaction_factory):raise EvidenceReaderError("trusted signed tenant transaction factory required")
  self.tx=transaction_factory
 def list_evidence(self,*,tenant_id,limit=50,offset=0):
  try:tenant=str(uuid.UUID(tenant_id))
  except (ValueError,TypeError,AttributeError):raise EvidenceReaderError("authenticated tenant UUID required") from None
  if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=100:raise EvidenceReaderError("limit must be 1..100")
  if isinstance(offset,bool) or not isinstance(offset,int) or not 0<=offset<=100000:raise EvidenceReaderError("offset must be 0..100000")
  with self.tx(tenant_id=tenant) as conn:
   cur=conn.cursor()
   try:
    cur.execute("""SELECT evidence_id::text,actor_id::text,reservation_id::text,execution_id,
      event_type,payload_json,payload_sha256,occurred_at
      FROM axis_skill_execution_evidence WHERE tenant_id=%s
      ORDER BY occurred_at DESC,evidence_id DESC LIMIT %s OFFSET %s""",(tenant,limit,offset))
    rows=cur.fetchall()
    return [{"evidence_id":r[0],"actor_id":r[1],"reservation_id":r[2],
      "execution_id":r[3],"event_type":r[4],
      "payload":json.loads(r[5]) if isinstance(r[5],str) else r[5],
      "payload_sha256":str(r[6]).strip(),
      "occurred_at":r[7].isoformat() if hasattr(r[7],"isoformat") else str(r[7])} for r in rows]
   finally:cur.close()
