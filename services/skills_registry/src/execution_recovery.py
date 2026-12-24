"""Lease-fenced reconciliation for uncertain Skill executions.

This worker only inspects an existing runtime operation by its original
idempotency key. It deliberately has no execute/dispatch capability.
"""
from __future__ import annotations

import re
import uuid
from typing import Any, Callable, Mapping

_SHA = re.compile(r"^[a-f0-9]{64}$")
_KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")


def _uuid(value: Any, field: str) -> str:
    try:
        return str(uuid.UUID(value))
    except (TypeError, ValueError, AttributeError):
        raise ExecutionRecoveryError(f"{field} must be a UUID") from None


class ExecutionRecoveryError(RuntimeError):
    pass


class ExecutionRecoveryCoordinator:
    def __init__(self, *, store: Any, runtime_inspector: Any,
                 worker_id: str, lease_seconds: int = 60):
        if not callable(getattr(store, "recovery_claim", None)) or not callable(
            getattr(store, "recovery_finalize", None)
        ):
            raise TypeError("store recovery_claim and recovery_finalize are required")
        if not callable(getattr(runtime_inspector, "lookup", None)):
            raise TypeError("runtime_inspector.lookup is required")
        try:
            self.worker_id = str(uuid.UUID(worker_id))
        except (TypeError, ValueError, AttributeError):
            raise ValueError("worker_id must be a UUID") from None
        if isinstance(lease_seconds, bool) or not isinstance(lease_seconds, int) or not 5 <= lease_seconds <= 900:
            raise ValueError("lease_seconds must be between 5 and 900")
        self.store = store
        self.runtime = runtime_inspector
        self.lease_seconds = lease_seconds

    def recover_pending(self, *, tenant_id: str, actor_id: str,
                        limit: int = 50) -> list[Mapping[str, Any]]:
        """Discover and reconcile expired/pending cases for one tenant actor."""
        if not callable(getattr(self.store, "recovery_pending", None)):
            raise TypeError("store.recovery_pending is required for batch recovery")
        tenant = _uuid(tenant_id, "tenant_id")
        actor = _uuid(actor_id, "actor_id")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 500:
            raise ExecutionRecoveryError("limit must be between 1 and 500")
        cases = self.store.recovery_pending(
            tenant_id=tenant, actor_id=actor, limit=limit)
        if not isinstance(cases, list):
            raise ExecutionRecoveryError("recovery_pending must return a list")
        results = []
        for item in cases:
            try:
                if not isinstance(item, Mapping):
                    raise ExecutionRecoveryError("recovery case must be an object")
                results.append(self.recover(
                    tenant_id=tenant, actor_id=actor,
                    reservation_id=item.get("reservation_id"),
                    idempotency_key=item.get("idempotency_key")))
            except Exception as exc:
                results.append({"status": "worker_error",
                                "error_code": type(exc).__name__})
        return results

    def recover(self, *, tenant_id: str, actor_id: str, reservation_id: str,
                idempotency_key: str) -> Mapping[str, Any]:
        """Reconcile one reservation; never starts or repeats runtime work."""
        tenant = _uuid(tenant_id, "tenant_id")
        actor = _uuid(actor_id, "actor_id")
        reservation = _uuid(reservation_id, "reservation_id")
        if not isinstance(idempotency_key, str) or not _KEY.fullmatch(idempotency_key):
            raise ExecutionRecoveryError("idempotency_key is invalid")
        claim = self.store.recovery_claim(
            reservation_id=reservation, tenant_id=tenant,
            actor_id=actor, worker_id=self.worker_id,
            lease_seconds=self.lease_seconds,
        )
        if not isinstance(claim, Mapping):
            raise ExecutionRecoveryError("recovery claim must return an object")
        if claim.get("status") != "leased":
            return {"status": claim.get("status", "invalid_claim"),
                    "recovery_id": claim.get("recovery_id"),
                    "attempts": claim.get("attempts", 0)}

        try:
            receipt = self.runtime.lookup(
                tenant_id=tenant, actor_id=actor,
                idempotency_key=idempotency_key,
            )
        except Exception:
            receipt = None

        # Runtime lookup must return a receipt already authenticated by the
        # host's signature-verification adapter. Unknown/untrusted means review,
        # never redispatch.
        if not isinstance(receipt, Mapping) or receipt.get("verified") is not True:
            result = self.store.recovery_finalize(
                reservation_id=reservation, tenant_id=tenant,
                actor_id=actor, worker_id=self.worker_id,
                runtime_status="unknown", actual_cost_minor=0,
                result_sha256="", execution_id="",
                error_code="runtime_receipt_unavailable_or_unverified",
            )
            return {"status": result, "recovery_id": claim.get("recovery_id")}

        expected = {
            "tenant_id": tenant,
            "actor_id": actor,
            "idempotency_key": idempotency_key,
        }
        if any(receipt.get(k) != v for k, v in expected.items()):
            result = self.store.recovery_finalize(
                reservation_id=reservation_id, tenant_id=tenant_id,
                actor_id=actor_id, worker_id=self.worker_id,
                runtime_status="unknown", actual_cost_minor=0,
                result_sha256="", execution_id="",
                error_code="runtime_receipt_binding_mismatch",
            )
            return {"status": result, "recovery_id": claim.get("recovery_id")}

        status = receipt.get("status")
        actual = receipt.get("actual_cost_minor")
        digest = receipt.get("result_sha256")
        execution_id = receipt.get("execution_id")
        if (not isinstance(status, str) or status not in {"succeeded", "failed"}
            or isinstance(actual, bool) or not isinstance(actual, int) or actual < 0
            or not isinstance(digest, str) or not _SHA.fullmatch(digest)
            or not isinstance(execution_id, str) or not execution_id or len(execution_id) > 256):
            result = self.store.recovery_finalize(
                reservation_id=reservation_id, tenant_id=tenant_id,
                actor_id=actor_id, worker_id=self.worker_id,
                runtime_status="unknown", actual_cost_minor=0,
                result_sha256="", execution_id="",
                error_code="runtime_receipt_fields_invalid",
            )
            return {"status": result, "recovery_id": claim.get("recovery_id")}

        result = self.store.recovery_finalize(
            reservation_id=reservation, tenant_id=tenant,
            actor_id=actor, worker_id=self.worker_id,
            runtime_status=status, actual_cost_minor=actual,
            result_sha256=digest, execution_id=execution_id,
        )
        return {"status": result, "recovery_id": claim.get("recovery_id"),
                "runtime_status": status}
