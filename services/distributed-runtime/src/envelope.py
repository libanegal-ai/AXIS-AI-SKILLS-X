"""Canonical execution envelope signing and validation."""
from __future__ import annotations
import hashlib,hmac,json,re
from dataclasses import asdict
from typing import Any
from contracts import ExecutionEnvelope,EnvelopeSigner

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_SKILL=re.compile(r"^axis\.[a-z0-9_.-]{3,127}$")

def canonical_bytes(envelope: ExecutionEnvelope) -> bytes:
    value=asdict(envelope); value.pop("signature",None)
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()

class HMACEnvelopeSigner:
    """Reference signer. Production key must come from KMS/HSM with rotation."""
    def __init__(self,key:bytes):
        if not isinstance(key,bytes) or len(key)<32: raise ValueError("signing key must be at least 32 bytes")
        self._key=key
    def sign(self,canonical:bytes)->str: return hmac.new(self._key,canonical,hashlib.sha256).hexdigest()
    def verify(self,canonical:bytes,signature:str)->bool:
        return hmac.compare_digest(self.sign(canonical),str(signature))

def validate_envelope(envelope:ExecutionEnvelope,signer:EnvelopeSigner,*,now:int,max_ttl_seconds:int=900)->None:
    for name,value in (("message_id",envelope.message_id),("tenant_id",envelope.tenant_id),
      ("actor_id",envelope.actor_id),("request_id",envelope.request_id),
      ("correlation_id",envelope.correlation_id),("idempotency_key",envelope.idempotency_key)):
        if not isinstance(value,str) or not _ID.fullmatch(value): raise ValueError("invalid "+name)
    if not _SKILL.fullmatch(envelope.skill_id): raise ValueError("invalid skill id")
    if not isinstance(envelope.skill_version,str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",envelope.skill_version): raise ValueError("invalid skill version")
    if envelope.environment not in {"test","staging","production"}: raise ValueError("invalid environment")
    if isinstance(envelope.attempt,bool) or not isinstance(envelope.attempt,int) or envelope.attempt<1: raise ValueError("invalid attempt")
    if isinstance(envelope.issued_at,bool) or not isinstance(envelope.issued_at,int): raise ValueError("invalid issue time")
    if isinstance(envelope.expires_at,bool) or not isinstance(envelope.expires_at,int): raise ValueError("invalid expiry")
    if envelope.issued_at>now+60 or envelope.expires_at<=now or envelope.expires_at<=envelope.issued_at or envelope.expires_at-envelope.issued_at>max_ttl_seconds:
        raise ValueError("expired or invalid envelope lifetime")
    if not isinstance(envelope.payload,dict): raise ValueError("payload must be an object")
    encoded=canonical_bytes(envelope)
    if len(encoded)>1_000_000: raise ValueError("execution envelope too large")
    if not signer.verify(encoded,envelope.signature): raise ValueError("invalid envelope signature")
