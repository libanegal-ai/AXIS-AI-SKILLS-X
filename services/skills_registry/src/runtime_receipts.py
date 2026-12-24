"""Read-only runtime operation lookup and signed receipt verification.

The transport and JWKS verifier are injected by the deployment. The transport
must use HTTPS, GET-only access, bounded timeouts/responses, an egress allow-list,
and must never expose an execute/dispatch method to this adapter.
"""
from __future__ import annotations

import re
import time
from typing import Any, Callable, Mapping

_SHA256 = re.compile(r"^[a-f0-9]{64}$")


class RuntimeReceiptError(RuntimeError):
    """A runtime operation receipt could not be trusted."""


class SignedRuntimeReceiptInspector:
    """Inspect an existing operation and verify its compact RS256 receipt JWT."""

    def __init__(
        self,
        *,
        lookup_existing_operation: Callable[..., Mapping[str, Any]],
        verify_jwt: Callable[[str, tuple[str, ...]], Mapping[str, Any]],
        issuer: str,
        audience: str,
        clock: Callable[[], float] = time.time,
        max_lifetime_seconds: int = 900,
        clock_skew_seconds: int = 60,
    ):
        if not callable(lookup_existing_operation) or not callable(verify_jwt):
            raise TypeError("read-only operation lookup and JWT verifier are required")
        if not isinstance(issuer, str) or not issuer.startswith("https://"):
            raise ValueError("trusted HTTPS receipt issuer required")
        if not isinstance(audience, str) or not audience:
            raise ValueError("receipt audience required")
        if (isinstance(max_lifetime_seconds, bool)
                or not isinstance(max_lifetime_seconds, int)
                or not 30 <= max_lifetime_seconds <= 3600):
            raise ValueError("max_lifetime_seconds must be 30..3600")
        if (isinstance(clock_skew_seconds, bool)
                or not isinstance(clock_skew_seconds, int)
                or not 0 <= clock_skew_seconds <= 300):
            raise ValueError("clock_skew_seconds must be 0..300")
        self._lookup = lookup_existing_operation
        self._verify = verify_jwt
        self._issuer = issuer
        self._audience = audience
        self._clock = clock
        self._max_lifetime = max_lifetime_seconds
        self._skew = clock_skew_seconds

    def lookup(self, *, tenant_id: str, actor_id: str,
               idempotency_key: str) -> Mapping[str, Any] | None:
        """GET the original operation and return only verified signed claims."""
        try:
            response = self._lookup(
                tenant_id=tenant_id,
                actor_id=actor_id,
                idempotency_key=idempotency_key,
            )
            if response is None:
                return None
            if not isinstance(response, Mapping):
                raise RuntimeReceiptError("runtime lookup response must be an object")
            token = response.get("receipt_jwt")
            if not isinstance(token, str) or not token or len(token) > 16384:
                raise RuntimeReceiptError("signed runtime receipt is missing or oversized")
            claims = self._verify(token, ("RS256",))
            if not isinstance(claims, Mapping):
                raise RuntimeReceiptError("verified receipt claims must be an object")
            self._validate_claims(
                claims, tenant_id=tenant_id, actor_id=actor_id,
                idempotency_key=idempotency_key,
            )
            # Construct a narrow trusted object; do not forward arbitrary JWT claims.
            return {
                "verified": True,
                "tenant_id": claims["tenant_id"],
                "actor_id": claims["actor_id"],
                "idempotency_key": claims["idempotency_key"],
                "status": claims["status"],
                "actual_cost_minor": claims["actual_cost_minor"],
                "result_sha256": claims["result_sha256"],
                "execution_id": claims["execution_id"],
            }
        except RuntimeReceiptError:
            raise
        except Exception:
            # Do not leak JWT, transport, key or provider details to callers/logs.
            raise RuntimeReceiptError("runtime receipt lookup or verification failed") from None

    def _validate_claims(self, claims: Mapping[str, Any], *,
                         tenant_id: str, actor_id: str,
                         idempotency_key: str) -> None:
        now = self._clock()
        if isinstance(now, bool) or not isinstance(now, (int, float)):
            raise RuntimeReceiptError("trusted clock unavailable")
        if claims.get("iss") != self._issuer:
            raise RuntimeReceiptError("receipt issuer mismatch")
        aud = claims.get("aud")
        if not (aud == self._audience or
                isinstance(aud, list) and self._audience in aud
                and all(isinstance(x, str) for x in aud)):
            raise RuntimeReceiptError("receipt audience mismatch")
        issued = claims.get("iat")
        expires = claims.get("exp")
        not_before = claims.get("nbf", issued)
        if (isinstance(issued, bool) or not isinstance(issued, (int, float))
                or isinstance(expires, bool) or not isinstance(expires, (int, float))
                or isinstance(not_before, bool) or not isinstance(not_before, (int, float))
                or issued > now + self._skew or not_before > now + self._skew
                or expires < now - self._skew or expires <= issued
                or not_before > expires or expires - issued > self._max_lifetime):
            raise RuntimeReceiptError("receipt time claims invalid")
        if not isinstance(claims.get("jti"), str) or not claims["jti"] or len(claims["jti"]) > 256:
            raise RuntimeReceiptError("receipt unique identifier missing")
        if claims.get("typ") != "axis-runtime-receipt":
            raise RuntimeReceiptError("receipt token type mismatch")
        expected = {
            "tenant_id": tenant_id,
            "actor_id": actor_id,
            "idempotency_key": idempotency_key,
        }
        if any(claims.get(key) != value for key, value in expected.items()):
            raise RuntimeReceiptError("receipt operation binding mismatch")
        status = claims.get("status")
        if not isinstance(status, str) or status not in {"succeeded", "failed"}:
            raise RuntimeReceiptError("receipt terminal status invalid")
        cost = claims.get("actual_cost_minor")
        if isinstance(cost, bool) or not isinstance(cost, int) or cost < 0:
            raise RuntimeReceiptError("receipt cost invalid")
        digest = claims.get("result_sha256")
        if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise RuntimeReceiptError("receipt result digest invalid")
        execution_id = claims.get("execution_id")
        if not isinstance(execution_id, str) or not execution_id or len(execution_id) > 256:
            raise RuntimeReceiptError("receipt execution identifier invalid")
