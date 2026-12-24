"""PostgreSQL adapters for durable GCTI decisions, quota and execution evidence.

The host supplies transaction factories that establish signed tenant/actor context
and select narrowly privileged non-owner database roles. This module never opens
connections or reads credentials itself.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from typing import Any, Callable, Mapping

_EVENT = re.compile(r"^[a-z][a-z0-9_.-]{2,95}$")
_SHA = re.compile(r"^[a-f0-9]{64}$")


class GovernanceStoreError(RuntimeError):
    pass


def _identity(tenant_id: Any, actor_id: Any) -> tuple[str, str]:
    try:
        return str(uuid.UUID(tenant_id)), str(uuid.UUID(actor_id))
    except (TypeError, ValueError, AttributeError):
        raise GovernanceStoreError("tenant_id and actor_id must be UUIDs") from None


def _canonical(value: Mapping[str, Any]) -> tuple[str, str]:
    try:
        body = json.dumps(dict(value), sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError):
        raise GovernanceStoreError("evidence must be finite JSON-compatible data") from None
    return body, hashlib.sha256(body.encode("utf-8")).hexdigest()


class PostgresSkillsGovernanceStore:
    """Durable host adapters backed by governance migrations 005 and 006.

    transaction_for_identity(tenant_id, actor_id) must establish trusted signed
    PostgreSQL context and return a transaction context manager yielding a DB-API
    connection. policy_transaction_for_identity should select the separate GCTI
    policy-writer role; recovery_transaction_for_identity must select the
    dedicated axis_skills_recovery_worker role. Runtime transactions should use
    the least-privilege execution role. Never use a superuser or BYPASSRLS role.
    """

    def __init__(self, *, transaction_for_identity: Callable,
                 policy_transaction_for_identity: Callable | None = None,
                 recovery_transaction_for_identity: Callable | None = None):
        if not callable(transaction_for_identity):
            raise TypeError("trusted transaction_for_identity adapter required")
        if policy_transaction_for_identity is not None and not callable(policy_transaction_for_identity):
            raise TypeError("policy transaction adapter must be callable")
        if not callable(recovery_transaction_for_identity):
            raise TypeError("dedicated recovery worker transaction adapter required")
        self.tx = transaction_for_identity
        self.policy_tx = policy_transaction_for_identity or transaction_for_identity
        self.recovery_tx = recovery_transaction_for_identity

    def record_policy_decision(self, *, tenant_id: str, actor_id: str,
                               skill_id: str, skill_version: str,
                               input_sha256: str, policy_version: str,
                               decision: str, reason_codes: list[str] | None = None,
                               approval_reference: str | None = None) -> str:
        tenant, actor = _identity(tenant_id, actor_id)
        if not isinstance(skill_id, str) or not skill_id or len(skill_id) > 128:
            raise GovernanceStoreError("invalid skill_id")
        if not isinstance(skill_version, str) or not skill_version or len(skill_version) > 100:
            raise GovernanceStoreError("invalid skill_version")
        if not isinstance(input_sha256, str) or not _SHA.fullmatch(input_sha256):
            raise GovernanceStoreError("input_sha256 must be lowercase SHA-256")
        if not isinstance(policy_version, str) or not policy_version or len(policy_version) > 64:
            raise GovernanceStoreError("policy_version is required")
        if decision not in {"allow", "deny"}:
            raise GovernanceStoreError("decision must be allow or deny")
        reasons = reason_codes or []
        if not isinstance(reasons, list) or any(not isinstance(x, str) or len(x) > 128 for x in reasons):
            raise GovernanceStoreError("reason_codes must be a list of short strings")
        body = json.dumps(reasons, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        with self.policy_tx(tenant, actor) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_gcti_policy_decisions
                    (tenant_id,actor_id,skill_id,skill_version,input_sha256,
                     policy_version,decision,reason_codes,approval_reference)
                    VALUES(%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s)
                    RETURNING decision_id::text""",
                    (tenant, actor, skill_id, skill_version, input_sha256,
                     policy_version, decision, body, approval_reference))
                row = cur.fetchone()
                if not row or not row[0]:
                    raise GovernanceStoreError("GCTI decision insert returned no identifier")
                return str(uuid.UUID(row[0]))
            finally:
                cur.close()

    def quota_reserve(self, *, tenant_id: str, actor_id: str, skill_id: str,
                      skill_version: str, idempotency_key: str,
                      input_sha256: str, estimated_cost_minor: int,
                      currency: str, policy_decision: Mapping[str, Any],
                      created_at: int | None = None) -> Mapping[str, Any]:
        tenant, actor = _identity(tenant_id, actor_id)
        if not isinstance(policy_decision, Mapping):
            raise GovernanceStoreError("durable GCTI decision reference required")
        try:
            decision_id = str(uuid.UUID(policy_decision.get("decision_id")))
        except (TypeError, ValueError, AttributeError):
            raise GovernanceStoreError("GCTI decision_id is required before quota reservation") from None
        if policy_decision.get("decision") != "allow":
            raise GovernanceStoreError("only a persisted GCTI allow decision may reserve quota")
        with self.tx(tenant, actor) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""SELECT reservation_id::text,reservation_status
                    FROM axis_skill_quota_reserve(%s,%s,%s,%s,%s,%s,%s)""",
                    (skill_id, skill_version, idempotency_key, input_sha256,
                     estimated_cost_minor, currency, decision_id))
                row = cur.fetchone()
                if row is None:
                    raise GovernanceStoreError("quota reservation returned no status")
                status = row[1]
                if status == "reserved":
                    reservation_id = str(uuid.UUID(row[0]))
                    # Create the recovery case in this same DB transaction as
                    # the quota reservation. Either both commit or neither does.
                    cur.execute("SELECT axis_skill_recovery_register(%s,%s)::text",
                                (reservation_id, idempotency_key))
                    recovery_row = cur.fetchone()
                    if not recovery_row or not recovery_row[0]:
                        raise GovernanceStoreError("atomic recovery registration returned no identifier")
                    return {"status": "reserved", "reservation_id": reservation_id,
                            "recovery_case_id": str(uuid.UUID(recovery_row[0]))}
                if isinstance(status, str) and status.startswith("replay:"):
                    # Never re-dispatch an existing idempotency key from this adapter.
                    return {"status": "replay", "reservation_id": str(uuid.UUID(row[0])),
                            "existing_status": status.split(":", 1)[1]}
                return {"status": status, "reservation_id": None}
            finally:
                cur.close()

    def quota_settle(self, *, reservation_id: str, tenant_id: str, actor_id: str,
                     status: str, actual_cost_minor: int, currency: str | None = None,
                     outcome: str | None = None) -> str:
        tenant, actor = _identity(tenant_id, actor_id)
        try:
            rid = str(uuid.UUID(reservation_id))
        except (TypeError, ValueError, AttributeError):
            raise GovernanceStoreError("reservation_id must be a UUID") from None
        mapped = {"cancelled_before_dispatch": "cancelled"}.get(status, status)
        if mapped not in {"settled", "cancelled", "failed"}:
            raise GovernanceStoreError("invalid terminal quota status")
        with self.tx(tenant, actor) as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT axis_skill_quota_settle(%s,%s,%s)",
                            (rid, mapped, actual_cost_minor))
                row = cur.fetchone()
                if not row or row[0] not in {"settled", "idempotent_replay"}:
                    raise GovernanceStoreError("quota settlement did not complete")
                return row[0]
            finally:
                cur.close()

    def recovery_register(self, *, reservation_id: str, tenant_id: str,
                          actor_id: str, idempotency_key: str) -> str:
        tenant, actor = _identity(tenant_id, actor_id)
        try:
            rid = str(uuid.UUID(reservation_id))
        except (TypeError, ValueError, AttributeError):
            raise GovernanceStoreError("reservation_id must be a UUID") from None
        if not isinstance(idempotency_key, str) or not 8 <= len(idempotency_key) <= 128:
            raise GovernanceStoreError("invalid recovery idempotency key")
        with self.tx(tenant, actor) as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT axis_skill_recovery_register(%s,%s)::text",
                            (rid, idempotency_key))
                row = cur.fetchone()
                if not row or not row[0]:
                    raise GovernanceStoreError("recovery registration returned no identifier")
                return str(uuid.UUID(row[0]))
            finally:
                cur.close()

    def recovery_pending(self, *, tenant_id: str, actor_id: str,
                         limit: int = 50) -> list[Mapping[str, str]]:
        tenant, actor = _identity(tenant_id, actor_id)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 500:
            raise GovernanceStoreError("recovery pending limit must be between 1 and 500")
        with self.recovery_tx(tenant, actor) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""SELECT reservation_id::text,idempotency_key
                    FROM axis_skill_execution_recovery
                    WHERE tenant_id=%s AND actor_id=%s
                      AND status IN ('pending','leased')
                      AND (status='pending' OR lease_expires_at<=now())
                    ORDER BY created_at LIMIT %s""", (tenant, actor, limit))
                rows = cur.fetchall()
                return [{"reservation_id": str(uuid.UUID(row[0])),
                         "idempotency_key": row[1]} for row in rows]
            finally:
                cur.close()

    def recovery_review_queue(self, *, tenant_id: str, actor_id: str,
                              limit: int = 100) -> list[Mapping[str, Any]]:
        """Read-only manual-review queue, scoped to the active tenant and actor."""
        tenant, actor = _identity(tenant_id, actor_id)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 500:
            raise GovernanceStoreError("recovery review limit must be between 1 and 500")
        with self.recovery_tx(tenant, actor) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""SELECT recovery_id::text,reservation_id::text,
                    idempotency_key,last_error_code,attempt_count,runtime_status,
                    execution_id,actual_cost_minor,created_at::text,updated_at::text
                    FROM axis_skill_execution_recovery
                    WHERE tenant_id=%s AND actor_id=%s AND status='needs_review'
                    ORDER BY updated_at LIMIT %s""", (tenant, actor, limit))
                rows = cur.fetchall()
                return [{
                    "recovery_id": str(uuid.UUID(row[0])),
                    "reservation_id": str(uuid.UUID(row[1])),
                    "idempotency_key": row[2],
                    "last_error_code": row[3],
                    "attempt_count": row[4],
                    "runtime_status": row[5],
                    "execution_id": row[6],
                    "actual_cost_minor": row[7],
                    "created_at": row[8],
                    "updated_at": row[9],
                } for row in rows]
            finally:
                cur.close()

    def recovery_claim(self, *, reservation_id: str, tenant_id: str,
                       actor_id: str, worker_id: str, lease_seconds: int = 60) -> Mapping[str, Any]:
        tenant, actor = _identity(tenant_id, actor_id)
        try:
            rid, worker = str(uuid.UUID(reservation_id)), str(uuid.UUID(worker_id))
        except (TypeError, ValueError, AttributeError):
            raise GovernanceStoreError("reservation_id and worker_id must be UUIDs") from None
        if isinstance(lease_seconds, bool) or not isinstance(lease_seconds, int) or not 5 <= lease_seconds <= 900:
            raise GovernanceStoreError("lease_seconds must be between 5 and 900")
        with self.recovery_tx(tenant, actor) as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT recovery_id::text,recovery_status,attempts "
                            "FROM axis_skill_recovery_claim(%s,%s,%s)",
                            (rid, worker, lease_seconds))
                row = cur.fetchone()
                if not row:
                    raise GovernanceStoreError("recovery claim returned no status")
                return {"recovery_id": str(uuid.UUID(row[0])) if row[0] else None,
                        "status": row[1], "attempts": row[2]}
            finally:
                cur.close()

    def recovery_finalize(self, *, reservation_id: str, tenant_id: str,
                          actor_id: str, worker_id: str, runtime_status: str,
                          actual_cost_minor: int, result_sha256: str,
                          execution_id: str, error_code: str | None = None) -> str:
        tenant, actor = _identity(tenant_id, actor_id)
        try:
            rid, worker = str(uuid.UUID(reservation_id)), str(uuid.UUID(worker_id))
        except (TypeError, ValueError, AttributeError):
            raise GovernanceStoreError("reservation_id and worker_id must be UUIDs") from None
        if runtime_status not in {"succeeded", "failed", "unknown"}:
            raise GovernanceStoreError("runtime_status must be succeeded, failed or unknown")
        if isinstance(actual_cost_minor, bool) or not isinstance(actual_cost_minor, int) or actual_cost_minor < 0:
            raise GovernanceStoreError("actual_cost_minor must be a non-negative integer")
        if runtime_status != "unknown" and (not isinstance(result_sha256, str) or not _SHA.fullmatch(result_sha256)):
            raise GovernanceStoreError("verified result SHA-256 is required")
        if runtime_status != "unknown" and (not isinstance(execution_id, str) or not execution_id or len(execution_id) > 256):
            raise GovernanceStoreError("verified execution_id is required")
        with self.recovery_tx(tenant, actor) as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT axis_skill_recovery_finalize(%s,%s,%s,%s,%s,%s,%s)",
                    (rid, worker, runtime_status, actual_cost_minor,
                     result_sha256 if runtime_status != "unknown" else None,
                     execution_id if runtime_status != "unknown" else None,
                     error_code))
                row = cur.fetchone()
                if not row or row[0] not in {"settled", "needs_review", "lease_lost"}:
                    raise GovernanceStoreError("recovery finalization returned an invalid status")
                return row[0]
            finally:
                cur.close()

    def evidence_append(self, event: Mapping[str, Any]) -> bool:
        if not isinstance(event, Mapping):
            raise GovernanceStoreError("evidence event must be an object")
        tenant, actor = _identity(event.get("tenant_id"), event.get("actor_id"))
        event_type = event.get("event_type")
        if not isinstance(event_type, str) or not _EVENT.fullmatch(event_type):
            raise GovernanceStoreError("invalid evidence event_type")
        body, digest = _canonical(event)
        event_key = hashlib.sha256((event_type + ":" + body).encode("utf-8")).hexdigest()
        reservation = event.get("reservation_id")
        if reservation is not None:
            try:
                reservation = str(uuid.UUID(reservation))
            except (TypeError, ValueError, AttributeError):
                raise GovernanceStoreError("reservation_id must be a UUID") from None
        execution_id = event.get("execution_id")
        if execution_id is not None and (not isinstance(execution_id, str) or len(execution_id) > 256):
            raise GovernanceStoreError("invalid execution_id")
        with self.tx(tenant, actor) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_skill_execution_evidence
                    (tenant_id,actor_id,reservation_id,execution_id,event_type,
                     payload_json,payload_sha256,event_key)
                    VALUES(%s,%s,%s,%s,%s,%s::jsonb,%s,%s)
                    ON CONFLICT(tenant_id,actor_id,event_key) DO NOTHING""",
                    (tenant, actor, reservation, execution_id, event_type,
                     body, digest, event_key))
                return True
            finally:
                cur.close()


class DurableGCTIPolicyAdapter:
    """Persist policy outcomes and bind their immutable decision ID to quota."""

    def __init__(self, *, engine: Any, store: PostgresSkillsGovernanceStore,
                 policy_version: str):
        if not callable(getattr(engine, "evaluate", None)):
            raise TypeError("GCTI engine.evaluate is required")
        if not isinstance(store, PostgresSkillsGovernanceStore):
            raise TypeError("PostgresSkillsGovernanceStore required")
        if not isinstance(policy_version, str) or not policy_version:
            raise ValueError("policy_version is required")
        self.engine, self.store, self.policy_version = engine, store, policy_version

    def evaluate(self, **kwargs):
        principal = kwargs.get("principal")
        tenant, actor = _identity(getattr(principal, "tenant_id", None),
                                  getattr(principal, "account_id", None))
        payload = kwargs.get("input_payload")
        if not isinstance(payload, Mapping):
            raise GovernanceStoreError("policy input payload must be an object")
        _, digest = _canonical(payload)
        skill_id, version = kwargs.get("skill_id"), kwargs.get("skill_version")
        try:
            result = self.engine.evaluate(**kwargs)
        except Exception:
            self.store.record_policy_decision(
                tenant_id=tenant, actor_id=actor, skill_id=skill_id,
                skill_version=version, input_sha256=digest,
                policy_version=self.policy_version, decision="deny",
                reason_codes=["policy_engine_denied"])
            raise
        if not isinstance(result, Mapping):
            raise GovernanceStoreError("GCTI engine returned an invalid decision")
        decision = dict(result)
        decision_type = decision.get("decision")
        expected_binding = {
            "tenant_id": tenant, "actor_id": actor,
            "skill_id": skill_id, "skill_version": version,
            "input_sha256": digest,
        }
        if any(decision.get(key) != value for key, value in expected_binding.items()):
            self.store.record_policy_decision(
                tenant_id=tenant, actor_id=actor, skill_id=skill_id,
                skill_version=version, input_sha256=digest,
                policy_version=self.policy_version, decision="deny",
                reason_codes=["decision_binding_mismatch"])
            raise GovernanceStoreError("GCTI decision is not bound to the authenticated request")
        if decision_type not in {"allow", "deny"}:
            raise GovernanceStoreError("GCTI engine returned an unknown decision")
        decision_id = self.store.record_policy_decision(
            tenant_id=tenant, actor_id=actor, skill_id=skill_id,
            skill_version=version, input_sha256=digest,
            policy_version=self.policy_version, decision=decision_type,
            reason_codes=decision.get("reason_codes", []),
            approval_reference=kwargs.get("approval_reference"))
        decision["decision_id"] = decision_id
        return decision
