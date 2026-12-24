"""Fail-closed adapter contract for KMS/secret-manager HMAC key retrieval.

Concrete cloud KMS clients are injected by the deployment. No cloud SDK,
credentials, network access, key material or persistent cache is bundled here.
"""
from __future__ import annotations
import re
from typing import Any,Callable,Mapping
from security import PolicyDenied

_KEY_ID=re.compile(r"^[A-Za-z0-9._-]{1,64}$")

class KMSHMACKeyProvider:
    """Resolve the active key on every signing operation; do not cache secrets.

    active_key_lookup() -> {"key_id": str, "status": "ACTIVE"}
    key_material_lookup(key_id) -> {"status": "ACTIVE"|"DECRYPT_ONLY"|"REVOKED",
                                     "secret": bytes}
    """
    def __init__(self,*,active_key_lookup:Callable[[],Mapping[str,Any]],
                 key_material_lookup:Callable[[str],Mapping[str,Any]]):
        if not callable(active_key_lookup) or not callable(key_material_lookup):
            raise ValueError("KMS active-key and key-material lookups are required")
        self._active=active_key_lookup
        self._material=key_material_lookup

    def __call__(self)->tuple[str,bytes]:
        try:
            active=self._active()
            if not isinstance(active,Mapping) or active.get("status")!="ACTIVE":
                raise PolicyDenied("no active signing key available")
            key_id=active.get("key_id")
            if not isinstance(key_id,str) or not _KEY_ID.fullmatch(key_id):
                raise PolicyDenied("invalid active signing key identifier")
            material=self._material(key_id)
            if not isinstance(material,Mapping) or material.get("status")!="ACTIVE":
                raise PolicyDenied("signing key is revoked or not active")
            secret=material.get("secret")
            if not isinstance(secret,bytes) or len(secret)<32:
                raise PolicyDenied("KMS key material must contain at least 256 bits")
            return key_id,secret
        except PolicyDenied:
            raise
        except Exception:
            raise PolicyDenied("KMS signing key resolution failed") from None
