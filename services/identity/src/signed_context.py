"""HMAC signed PostgreSQL transaction context adapter.

Key bytes are obtained per key id from a KMS/secret-manager adapter. This module
never persists or logs key material and never creates a database connection.
"""
from __future__ import annotations
import hashlib,hmac,re,uuid
from typing import Callable,Mapping,Any
from security import PolicyDenied

_KEY_ID=re.compile(r"^[A-Za-z0-9._-]{1,64}$")
_CONTEXT_ID=re.compile(r"^[A-Za-z0-9._:-]{1,128}$")

class SignedTenantContext:
 def __init__(self,*,active_key_provider:Callable[[],tuple[str,bytes]]):
  if not callable(active_key_provider): raise ValueError("KMS-backed active key provider required")
  self._provider=active_key_provider

 def build(self,*,tenant_id:str,actor_id:str,context_id:str|None=None)->dict:
  try: tenant=str(uuid.UUID(tenant_id));actor=str(uuid.UUID(actor_id))
  except (ValueError,TypeError,AttributeError): raise PolicyDenied("tenant and actor must be UUIDs") from None
  context=context_id or str(uuid.uuid4())
  if not isinstance(context,str) or not _CONTEXT_ID.fullmatch(context): raise PolicyDenied("invalid context id")
  key_id,secret=self._provider()
  if not isinstance(key_id,str) or not _KEY_ID.fullmatch(key_id): raise PolicyDenied("invalid signing key id")
  if not isinstance(secret,bytes) or len(secret)<32: raise PolicyDenied("signing key must contain at least 256 bits")
  material=f"{tenant}|{actor}|{context}|{key_id}".encode("utf-8")
  signature=hmac.new(secret,material,hashlib.sha256).hexdigest()
  return {"axis.tenant_id":tenant,"axis.actor_id":actor,"axis.context_id":context,
          "axis.context_key_id":key_id,"axis.context_signature":signature}

 @staticmethod
 def apply_transaction_local(cursor,context:Mapping[str,str])->None:
  if not callable(getattr(cursor,"execute",None)): raise ValueError("DB cursor required")
  required=("axis.tenant_id","axis.actor_id","axis.context_id","axis.context_key_id","axis.context_signature")
  if not isinstance(context,Mapping) or any(not isinstance(context.get(k),str) for k in required):
   raise PolicyDenied("complete signed transaction context required")
  for name in required:
   cursor.execute("SELECT set_config(%s, %s, true)",(name,context[name]))
