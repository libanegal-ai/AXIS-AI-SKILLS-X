"""AWS Secrets Manager adapter for the AXIS PostgreSQL HMAC context key.

SecretString JSON schema:
{"key_id":"axis-staging-v1","status":"ACTIVE","secret_base64":"..."}
The same key version must be provisioned into PostgreSQL's protected
axis_context_signing_keys verifier table by a separate privileged process.
"""
from __future__ import annotations

import base64
import json
import re
import threading
import time
from typing import Any

from security import PolicyDenied

_KEY_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
_SECRET_ARN = re.compile(
    r"^arn:(aws|aws-us-gov|aws-cn):secretsmanager:[a-z0-9-]+:[0-9]{12}:secret:.+$"
)


class AWSSecretsManagerHMACKeyProvider:
    """Return the active HMAC key from a protected Secrets Manager secret.

    The SDK client is injected by the host and must use short-lived workload
    credentials. A small in-process TTL cache limits API calls; set TTL to zero
    for tests or immediate rotation pickup. Cache contents are never logged.
    """

    def __init__(
        self,
        *,
        client: Any,
        secret_arn: str,
        cache_ttl_seconds: int = 30,
        clock: Any = time.monotonic,
    ):
        if not callable(getattr(client, "get_secret_value", None)):
            raise ValueError("AWS Secrets Manager client required")
        if not isinstance(secret_arn, str) or not _SECRET_ARN.fullmatch(secret_arn):
            raise ValueError("valid AWS Secrets Manager secret ARN required")
        if not isinstance(cache_ttl_seconds, int) or not 0 <= cache_ttl_seconds <= 300:
            raise ValueError("secret cache TTL must be between 0 and 300 seconds")
        if not callable(clock):
            raise ValueError("monotonic clock required")
        self._client = client
        self._arn = secret_arn
        self._ttl = cache_ttl_seconds
        self._clock = clock
        self._lock = threading.RLock()
        self._cached: tuple[str, bytes] | None = None
        self._expires = 0.0

    def invalidate(self) -> None:
        with self._lock:
            self._cached = None
            self._expires = 0.0

    def __call__(self) -> tuple[str, bytes]:
        with self._lock:
            now = self._clock()
            if self._cached is not None and now < self._expires:
                return self._cached
            try:
                response = self._client.get_secret_value(SecretId=self._arn)
                raw = response.get("SecretString")
                if not isinstance(raw, str) or len(raw) > 16384:
                    raise PolicyDenied("invalid Secrets Manager payload")
                payload = json.loads(raw)
                if not isinstance(payload, dict) or payload.get("status") != "ACTIVE":
                    raise PolicyDenied("active tenant HMAC key unavailable")
                key_id = payload.get("key_id")
                encoded = payload.get("secret_base64")
                if not isinstance(key_id, str) or not _KEY_ID.fullmatch(key_id):
                    raise PolicyDenied("invalid tenant HMAC key identifier")
                if not isinstance(encoded, str) or len(encoded) > 4096:
                    raise PolicyDenied("invalid tenant HMAC key encoding")
                secret = base64.b64decode(encoded, validate=True)
                if len(secret) < 32:
                    raise PolicyDenied("tenant HMAC key must contain at least 256 bits")
                result = (key_id, secret)
                if self._ttl:
                    self._cached = result
                    self._expires = now + self._ttl
                return result
            except PolicyDenied:
                raise
            except Exception:
                raise PolicyDenied("AWS Secrets Manager key retrieval failed") from None
