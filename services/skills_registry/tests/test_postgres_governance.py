import hashlib
import json
import unittest
import uuid
from contextlib import contextmanager
from types import SimpleNamespace

from postgres_governance import (
    DurableGCTIPolicyAdapter, GovernanceStoreError,
    PostgresSkillsGovernanceStore,
)

TENANT = "11111111-1111-4111-8111-111111111111"
ACTOR = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
DECISION = "33333333-3333-4333-8333-333333333333"
RESERVATION = "44444444-4444-4444-8444-444444444444"
RECOVERY = "77777777-7777-4777-8777-777777777777"
WORKER = "88888888-8888-4888-8888-888888888888"


class FakeCursor:
    def __init__(self):
        self.sql = ""
        self.params = None
        self.row = None
        self.statements = []
    def execute(self, sql, params):
        self.sql, self.params = sql, params
        self.statements.append(sql)
        if "INSERT INTO axis_gcti_policy_decisions" in sql:
            self.row = (DECISION,)
        elif "axis_skill_quota_reserve" in sql:
            self.row = (RESERVATION, "reserved")
        elif "axis_skill_quota_settle" in sql:
            self.row = ("settled",)
        elif "axis_skill_recovery_register" in sql:
            self.row = (RECOVERY,)
        elif "axis_skill_recovery_claim" in sql:
            self.row = (RECOVERY, "leased", 1)
        elif "axis_skill_recovery_finalize" in sql:
            self.row = ("needs_review" if params[2] == "unknown" else "settled",)
        else:
            self.row = None
    def fetchone(self):
        return self.row
    def fetchall(self):
        if "SELECT recovery_id::text,reservation_id::text" in self.sql:
            return [(RECOVERY, RESERVATION, "recovery-key-0001", "runtime_timeout",
                     3, "unknown", None, None, "2026-12-24T00:00:00+00:00",
                     "2026-12-24T00:01:00+00:00")]
        return [(RESERVATION, "recovery-key-0001")]
    def close(self):
        pass


class FakeConnection:
    def __init__(self, cursor):
        self._cursor = cursor
    def cursor(self):
        return self._cursor


class FakeTransactions:
    def __init__(self):
        self.calls = []
        self.cursors = []
    @contextmanager
    def transaction(self, tenant, actor):
        self.calls.append((tenant, actor))
        cursor = FakeCursor()
        self.cursors.append(cursor)
        yield FakeConnection(cursor)


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.tx = FakeTransactions()
        self.store = PostgresSkillsGovernanceStore(
            transaction_for_identity=self.tx.transaction,
            policy_transaction_for_identity=self.tx.transaction,
            recovery_transaction_for_identity=self.tx.transaction,
        )

    def test_persist_policy_decision_returns_immutable_reference(self):
        result = self.store.record_policy_decision(
            tenant_id=TENANT, actor_id=ACTOR, skill_id="axis.demo.skill",
            skill_version="1.0.0", input_sha256="a"*64,
            policy_version="gcti-v1", decision="allow",
        )
        self.assertEqual(result, DECISION)
        self.assertIn("axis_gcti_policy_decisions", self.tx.cursors[-1].sql)

    def test_quota_reserve_requires_persisted_allow(self):
        with self.assertRaisesRegex(GovernanceStoreError, "decision_id is required"):
            self.store.quota_reserve(
                tenant_id=TENANT, actor_id=ACTOR, skill_id="axis.demo.skill",
                skill_version="1.0.0", idempotency_key="idem-key-000001",
                input_sha256="a"*64, estimated_cost_minor=10, currency="GBP",
                policy_decision={"decision": "allow"},
            )

    def test_quota_reserve_calls_atomic_database_function(self):
        result = self.store.quota_reserve(
            tenant_id=TENANT, actor_id=ACTOR, skill_id="axis.demo.skill",
            skill_version="1.0.0", idempotency_key="idem-key-000001",
            input_sha256="a"*64, estimated_cost_minor=10, currency="GBP",
            policy_decision={"decision": "allow", "decision_id": DECISION},
        )
        self.assertEqual(result, {"status": "reserved", "reservation_id": RESERVATION,
                                 "recovery_case_id": RECOVERY})
        self.assertTrue(any("axis_skill_quota_reserve" in q for q in self.tx.cursors[-1].statements))
        self.assertTrue(any("axis_skill_recovery_register" in q for q in self.tx.cursors[-1].statements))

    def test_settlement_is_actor_bound_and_maps_pre_dispatch_cancel(self):
        result = self.store.quota_settle(
            reservation_id=RESERVATION, tenant_id=TENANT, actor_id=ACTOR,
            status="cancelled_before_dispatch", actual_cost_minor=0,
        )
        self.assertEqual(result, "settled")
        self.assertEqual(self.tx.calls[-1], (TENANT, ACTOR))
        self.assertEqual(self.tx.cursors[-1].params[1], "cancelled")

    def test_recovery_operations_require_separate_worker_transaction(self):
        app_tx, recovery_tx = FakeTransactions(), FakeTransactions()
        store = PostgresSkillsGovernanceStore(
            transaction_for_identity=app_tx.transaction,
            recovery_transaction_for_identity=recovery_tx.transaction)
        store.recovery_pending(tenant_id=TENANT, actor_id=ACTOR, limit=5)
        self.assertEqual(app_tx.calls, [])
        self.assertEqual(recovery_tx.calls, [(TENANT, ACTOR)])

    def test_missing_recovery_worker_adapter_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "dedicated recovery worker"):
            PostgresSkillsGovernanceStore(transaction_for_identity=self.tx.transaction)

    def test_recovery_pending_discovery_is_tenant_actor_bound(self):
        rows = self.store.recovery_pending(
            tenant_id=TENANT, actor_id=ACTOR, limit=10)
        self.assertEqual(rows, [{"reservation_id": RESERVATION,
                                 "idempotency_key": "recovery-key-0001"}])
        self.assertEqual(self.tx.calls[-1], (TENANT, ACTOR))

    def test_manual_review_queue_is_read_only_and_actor_bound(self):
        rows = self.store.recovery_review_queue(
            tenant_id=TENANT, actor_id=ACTOR, limit=20)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["last_error_code"], "runtime_timeout")
        self.assertEqual(rows[0]["attempt_count"], 3)
        self.assertEqual(self.tx.calls[-1], (TENANT, ACTOR))
        self.assertIn("status='needs_review'", self.tx.cursors[-1].sql)
        self.assertTrue(self.tx.cursors[-1].sql.lstrip().startswith("SELECT"))

    def test_recovery_registration_claim_and_finalization_are_tenant_bound(self):
        recovery_id = self.store.recovery_register(
            reservation_id=RESERVATION, tenant_id=TENANT,
            actor_id=ACTOR, idempotency_key="recovery-key-0001")
        self.assertEqual(recovery_id, RECOVERY)
        claim = self.store.recovery_claim(
            reservation_id=RESERVATION, tenant_id=TENANT,
            actor_id=ACTOR, worker_id=WORKER, lease_seconds=60)
        self.assertEqual(claim["status"], "leased")
        self.assertEqual(claim["recovery_id"], RECOVERY)
        final = self.store.recovery_finalize(
            reservation_id=RESERVATION, tenant_id=TENANT, actor_id=ACTOR,
            worker_id=WORKER, runtime_status="succeeded",
            actual_cost_minor=10, result_sha256="a"*64,
            execution_id="runtime-op-001")
        self.assertEqual(final, "settled")
        self.assertEqual(self.tx.calls[-1], (TENANT, ACTOR))

    def test_recovery_finalize_unknown_outcome_does_not_assume_success(self):
        result = self.store.recovery_finalize(
            reservation_id=RESERVATION, tenant_id=TENANT, actor_id=ACTOR,
            worker_id=WORKER, runtime_status="unknown",
            actual_cost_minor=0, result_sha256="", execution_id="",
            error_code="runtime_unavailable")
        self.assertEqual(result, "needs_review")

    def test_evidence_append_uses_deterministic_integrity_keys(self):
        event = {"tenant_id": TENANT, "actor_id": ACTOR,
                 "event_type": "skills.execution.completed",
                 "reservation_id": RESERVATION, "result": {"ok": True}}
        self.assertTrue(self.store.evidence_append(event))
        sql = self.tx.cursors[-1].sql
        self.assertIn("ON CONFLICT(tenant_id,actor_id,event_key) DO NOTHING", sql)
        self.assertEqual(len(self.tx.cursors[-1].params[-1]), 64)

    def test_invalid_evidence_identity_is_rejected(self):
        with self.assertRaises(GovernanceStoreError):
            self.store.evidence_append({"tenant_id": TENANT, "actor_id": "bad",
                                        "event_type": "skills.execution.completed"})

    def test_policy_adapter_persists_and_returns_decision_reference(self):
        def evaluate(**kw):
            digest = hashlib.sha256(json.dumps(kw["input_payload"], sort_keys=True,
                separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()
            return {"decision": "allow", "tenant_id": TENANT, "actor_id": ACTOR,
                "skill_id": "axis.demo.skill", "skill_version": "1.0.0",
                "input_sha256": digest}
        engine = SimpleNamespace(evaluate=evaluate)
        adapter = DurableGCTIPolicyAdapter(
            engine=engine, store=self.store, policy_version="gcti-v1")
        principal = SimpleNamespace(tenant_id=TENANT, account_id=ACTOR)
        result = adapter.evaluate(
            principal=principal, skill_id="axis.demo.skill",
            skill_version="1.0.0", input_payload={"x": 1})
        self.assertEqual(result["decision_id"], DECISION)

    def test_policy_adapter_persists_denial_before_raising(self):
        def deny(**kw):
            raise PermissionError("denied")
        adapter = DurableGCTIPolicyAdapter(
            engine=SimpleNamespace(evaluate=deny), store=self.store,
            policy_version="gcti-v1")
        principal = SimpleNamespace(tenant_id=TENANT, account_id=ACTOR)
        with self.assertRaises(PermissionError):
            adapter.evaluate(principal=principal, skill_id="axis.demo.skill",
                skill_version="1.0.0", input_payload={"x": 1})
        self.assertIn("axis_gcti_policy_decisions", self.tx.cursors[-1].sql)
        self.assertEqual(self.tx.cursors[-1].params[6], "deny")

    def test_connection_pool_exhaustion_fails_closed_and_recovers(self):
        attempts = {"count": 0}
        delegate = self.tx.transaction

        @contextmanager
        def fail_once(tenant, actor):
            attempts["count"] += 1
            if attempts["count"] == 1:
                raise TimeoutError("simulated database connection pool exhaustion")
            with delegate(tenant, actor) as conn:
                yield conn

        store = PostgresSkillsGovernanceStore(
            transaction_for_identity=fail_once,
            policy_transaction_for_identity=fail_once,
            recovery_transaction_for_identity=fail_once,
        )
        kwargs = dict(
            tenant_id=TENANT, actor_id=ACTOR, skill_id="axis.demo.skill",
            skill_version="1.0.0", idempotency_key="pool-recovery-0001",
            input_sha256="a"*64, estimated_cost_minor=10, currency="GBP",
            policy_decision={"decision": "allow", "decision_id": DECISION},
        )
        with self.assertRaisesRegex(TimeoutError, "connection pool exhaustion"):
            store.quota_reserve(**kwargs)
        # A later transaction can recover; the failed acquisition issued no SQL.
        result = store.quota_reserve(**kwargs)
        self.assertEqual(result, {"status": "reserved", "reservation_id": RESERVATION,
                                 "recovery_case_id": RECOVERY})
        self.assertEqual(attempts["count"], 2)


if __name__ == "__main__":
    unittest.main()
