"""Bounded recovery worker loop driven by a trusted tenant/actor work source.

The identity source is a control-plane adapter, not a database query performed
with a cross-tenant/bypass-RLS credential. The service performs no dispatch.
"""
from __future__ import annotations

import uuid
from typing import Any, Callable, Mapping


class RecoveryWorkerServiceError(RuntimeError):
    pass


class RecoveryWorkerService:
    def __init__(self, *, coordinator: Any, identity_source: Any,
                 metrics: Callable[[Mapping[str, Any]], None],
                 max_identities_per_run: int = 50,
                 cases_per_identity: int = 25):
        if not callable(getattr(coordinator, "recover_pending", None)):
            raise TypeError("coordinator.recover_pending is required")
        if not callable(getattr(identity_source, "list_due_identities", None)):
            raise TypeError("trusted identity_source.list_due_identities is required")
        if not callable(metrics):
            raise TypeError("metrics callback is required")
        for name, value, maximum in (
            ("max_identities_per_run", max_identities_per_run, 100),
            ("cases_per_identity", cases_per_identity, 100),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= maximum:
                raise ValueError(f"{name} must be between 1 and {maximum}")
        self.coordinator = coordinator
        self.identity_source = identity_source
        self.metrics = metrics
        self.max_identities = max_identities_per_run
        self.cases_per_identity = cases_per_identity

    def run_once(self) -> Mapping[str, int]:
        """Process one bounded batch; failures are counted without leaking data."""
        identities = self.identity_source.list_due_identities(
            limit=self.max_identities)
        if not isinstance(identities, list) or len(identities) > self.max_identities:
            raise RecoveryWorkerServiceError("identity source returned an invalid batch")
        seen = set()
        totals = {"identities": 0, "cases": 0, "settled": 0,
                  "needs_review": 0, "busy": 0, "worker_error": 0}
        for identity in identities:
            try:
                if not isinstance(identity, Mapping):
                    raise ValueError("identity record must be an object")
                tenant = str(uuid.UUID(identity.get("tenant_id")))
                actor = str(uuid.UUID(identity.get("actor_id")))
                pair = (tenant, actor)
                if pair in seen:
                    continue
                seen.add(pair)
                totals["identities"] += 1
                results = self.coordinator.recover_pending(
                    tenant_id=tenant, actor_id=actor,
                    limit=self.cases_per_identity)
                for result in results:
                    totals["cases"] += 1
                    status = result.get("status") if isinstance(result, Mapping) else None
                    if status not in {"settled", "needs_review", "busy"}:
                        status = "worker_error"
                    totals[status] += 1
            except Exception as exc:
                totals["worker_error"] += 1
                self.metrics({"event": "recovery.identity_batch_error",
                              "error_code": type(exc).__name__})
        self.metrics({"event": "recovery.batch_completed", **totals})
        return totals
