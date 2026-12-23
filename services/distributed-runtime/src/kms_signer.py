"""AWS KMS asymmetric envelope signer with explicit key-version routing."""
from __future__ import annotations
import base64, hashlib, re
from typing import Mapping, Any
_KEY_ID = re.compile(r"^[A-Za-z0-9:/_-]{1,256}$")
_PREFIX = "axis-kms-v1"
class KmsEnvelopeSigner:
    """KMS ECDSA_SHA_256 signer; verification supports retained key versions."""
    def __init__(self, kms_client: Any, *, key_id: str, verify_keys: Mapping[str,str] | None = None):
        if not isinstance(key_id,str) or not _KEY_ID.fullmatch(key_id): raise ValueError("invalid KMS key identifier")
        keys=dict(verify_keys or {}); keys.setdefault(key_id,key_id)
        if any(not isinstance(k,str) or not _KEY_ID.fullmatch(k) or not isinstance(v,str) or not _KEY_ID.fullmatch(v) for k,v in keys.items()):
            raise ValueError("invalid verification key map")
        self._kms=kms_client; self._active_key_id=key_id; self._verify_keys=keys
    def sign(self, canonical: bytes) -> str:
        if not isinstance(canonical,bytes): raise TypeError("canonical payload must be bytes")
        response=self._kms.sign(KeyId=self._active_key_id,Message=hashlib.sha256(canonical).digest(),
            MessageType="DIGEST",SigningAlgorithm="ECDSA_SHA_256")
        encoded=base64.urlsafe_b64encode(response["Signature"]).decode("ascii").rstrip("=")
        key_token=base64.urlsafe_b64encode(self._active_key_id.encode("utf-8")).decode("ascii").rstrip("=")
        return f"{_PREFIX}:{key_token}:{encoded}"
    def verify(self, canonical: bytes, signature: str) -> bool:
        if not isinstance(canonical,bytes) or not isinstance(signature,str): return False
        parts=signature.split(":",2)
        if len(parts)!=3 or parts[0]!=_PREFIX: return False
        try:
            key_id=base64.urlsafe_b64decode(parts[1]+"="*(-len(parts[1])%4)).decode("utf-8")
        except Exception: return False
        key_arn=self._verify_keys.get(key_id)
        if key_arn is None: return False
        try:
            raw=base64.urlsafe_b64decode(parts[2]+"="*(-len(parts[2])%4))
            result=self._kms.verify(KeyId=key_arn,Message=hashlib.sha256(canonical).digest(),
                MessageType="DIGEST",Signature=raw,SigningAlgorithm="ECDSA_SHA_256")
            return result.get("SignatureValid") is True
        except Exception: return False
    @property
    def active_key_id(self): return self._active_key_id
    @property
    def verification_key_ids(self): return tuple(sorted(self._verify_keys))
