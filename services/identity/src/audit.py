"""Parameterized PostgreSQL append-only audit sink contract."""
from dataclasses import dataclass
from typing import Any, Callable, Mapping
import json,re

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_EVENT=re.compile(r"^[a-z][a-z0-9._:-]{1,127}$")
_FORBIDDEN={"password","password_hash","access_token","refresh_token","authorization","secret","private_key","client_secret"}

@dataclass(frozen=True)
class AuditContext:
    tenant_id:str
    actor_id:str
    request_id:str
    correlation_id:str

def safe_audit_payload(value:Mapping[str,Any])->str:
    if not isinstance(value,Mapping): raise ValueError("audit payload must be a mapping")
    def inspect(node):
        if isinstance(node,dict):
            for key,item in node.items():
                if str(key).lower() in _FORBIDDEN: raise ValueError("credential field forbidden in audit")
                inspect(item)
        elif isinstance(node,list):
            for item in node: inspect(item)
    inspect(dict(value))
    result=json.dumps(dict(value),sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    if len(result.encode("utf-8"))>16384: raise ValueError("audit payload too large")
    return result

class PostgresAuditSink:
    INSERT_SQL=("INSERT INTO axis_tenant_audit_events "
      "(tenant_id,actor_id,request_id,correlation_id,event_type,event_payload,sequence,previous_hash,event_hash) "
      "VALUES (%s,%s,%s,%s,%s,%s::jsonb,0,repeat('0',64),repeat('0',64)) "
      "RETURNING id,sequence,previous_hash,event_hash,occurred_at")
    def __init__(self,executor:Callable[[str,tuple[Any,...]],Any]):
        if not callable(executor): raise TypeError("parameterized SQL executor required")
        self._execute=executor
    def append(self,context:AuditContext,event_type:str,payload:Mapping[str,Any])->Any:
        for field,value in (("tenant_id",context.tenant_id),("actor_id",context.actor_id),
          ("request_id",context.request_id),("correlation_id",context.correlation_id)):
            if not isinstance(value,str) or not _ID.fullmatch(value): raise ValueError("invalid "+field)
        if not isinstance(event_type,str) or not _EVENT.fullmatch(event_type): raise ValueError("invalid event type")
        encoded=safe_audit_payload(payload)
        return self._execute(self.INSERT_SQL,(context.tenant_id,context.actor_id,context.request_id,
          context.correlation_id,event_type,encoded))
