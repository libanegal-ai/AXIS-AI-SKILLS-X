import unittest
from execution_recovery import ExecutionRecoveryCoordinator, ExecutionRecoveryError

TENANT = "11111111-1111-4111-8111-111111111111"
ACTOR = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
RESERVATION = "44444444-4444-4444-8444-444444444444"
WORKER = "55555555-5555-4555-8555-555555555555"
KEY = "axis-recovery-key-001"


class FakeStore:
    def __init__(self, claim_status="leased", final_status="settled"):
        self.claim_status = claim_status
        self.final_status = final_status
        self.claims = []
        self.finalizations = []

    def recovery_pending(self, **kwargs):
        return [{"reservation_id": RESERVATION, "idempotency_key": KEY}]

    def recovery_claim(self, **kwargs):
        self.claims.append(kwargs)
        return {"status": self.claim_status, "recovery_id": "recovery-1", "attempts": 1}

    def recovery_finalize(self, **kwargs):
        self.finalizations.append(kwargs)
        return self.final_status


class FakeRuntime:
    def __init__(self, receipt=None, error=None):
        self.receipt = receipt
        self.error = error
        self.calls = []

    def lookup(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return self.receipt


def receipt(**overrides):
    data = {
        "verified": True, "tenant_id": TENANT, "actor_id": ACTOR,
        "idempotency_key": KEY, "status": "succeeded",
        "actual_cost_minor": 20, "result_sha256": "a" * 64,
        "execution_id": "runtime-op-001",
    }
    data.update(overrides)
    return data


class ExecutionRecoveryTests(unittest.TestCase):
    def coordinator(self, store=None, runtime=None):
        return ExecutionRecoveryCoordinator(
            store=store or FakeStore(), runtime_inspector=runtime or FakeRuntime(receipt()),
            worker_id=WORKER,
        )

    def call(self, coordinator):
        return coordinator.recover(
            tenant_id=TENANT, actor_id=ACTOR,
            reservation_id=RESERVATION, idempotency_key=KEY,
        )

    def test_batch_worker_discovers_and_reconciles_pending_cases(self):
        store, runtime = FakeStore(), FakeRuntime(receipt())
        results = self.coordinator(store, runtime).recover_pending(
            tenant_id=TENANT, actor_id=ACTOR, limit=5)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["status"], "settled")
        self.assertEqual(len(runtime.calls), 1)

    def test_verified_success_is_reconciled_without_dispatch(self):
        store, runtime = FakeStore(), FakeRuntime(receipt())
        result = self.call(self.coordinator(store, runtime))
        self.assertEqual(result["status"], "settled")
        self.assertEqual(store.finalizations[0]["runtime_status"], "succeeded")
        self.assertEqual(len(runtime.calls), 1)
        self.assertFalse(hasattr(runtime, "execute"))

    def test_verified_failure_is_terminally_recorded(self):
        store = FakeStore()
        self.call(self.coordinator(store, FakeRuntime(receipt(status="failed"))))
        self.assertEqual(store.finalizations[0]["runtime_status"], "failed")

    def test_unknown_runtime_state_goes_to_manual_review(self):
        store = FakeStore(final_status="needs_review")
        result = self.call(self.coordinator(store, FakeRuntime(error=TimeoutError())))
        self.assertEqual(result["status"], "needs_review")
        self.assertEqual(store.finalizations[0]["runtime_status"], "unknown")

    def test_unverified_receipt_is_never_trusted(self):
        store = FakeStore(final_status="needs_review")
        self.call(self.coordinator(store, FakeRuntime(receipt(verified=False))))
        self.assertEqual(store.finalizations[0]["runtime_status"], "unknown")

    def test_cross_tenant_or_wrong_key_receipt_is_fenced(self):
        store = FakeStore(final_status="needs_review")
        self.call(self.coordinator(store, FakeRuntime(receipt(actor_id="other"))))
        self.assertEqual(store.finalizations[0]["runtime_status"], "unknown")

    def test_invalid_receipt_fields_are_fenced(self):
        store = FakeStore(final_status="needs_review")
        self.call(self.coordinator(store, FakeRuntime(receipt(result_sha256="bad"))))
        self.assertEqual(store.finalizations[0]["runtime_status"], "unknown")

    def test_active_or_settled_case_is_not_inspected(self):
        store, runtime = FakeStore(claim_status="busy"), FakeRuntime(receipt())
        result = self.call(self.coordinator(store, runtime))
        self.assertEqual(result["status"], "busy")
        self.assertEqual(runtime.calls, [])
        self.assertEqual(store.finalizations, [])

    def test_invalid_tenant_actor_and_reservation_ids_are_rejected_before_lookup(self):
        store, runtime = FakeStore(), FakeRuntime(receipt())
        worker = self.coordinator(store, runtime)
        with self.assertRaisesRegex(ExecutionRecoveryError, "tenant_id must be a UUID"):
            worker.recover(tenant_id="bad", actor_id=ACTOR,
                reservation_id=RESERVATION, idempotency_key=KEY)
        with self.assertRaisesRegex(ExecutionRecoveryError, "reservation_id must be a UUID"):
            worker.recover(tenant_id=TENANT, actor_id=ACTOR,
                reservation_id="bad", idempotency_key=KEY)
        self.assertEqual(store.claims, [])
        self.assertEqual(runtime.calls, [])

    def test_malformed_status_type_is_fenced_without_type_error(self):
        store = FakeStore(final_status="needs_review")
        self.call(self.coordinator(store, FakeRuntime(receipt(status=[]))))
        self.assertEqual(store.finalizations[0]["runtime_status"], "unknown")

    def test_batch_continues_after_one_bad_recovery_record(self):
        class BatchStore(FakeStore):
            def recovery_pending(self, **kwargs):
                return [
                    {"reservation_id": "not-a-uuid", "idempotency_key": KEY},
                    {"reservation_id": RESERVATION, "idempotency_key": KEY},
                ]
        store, runtime = BatchStore(), FakeRuntime(receipt())
        results = self.coordinator(store, runtime).recover_pending(
            tenant_id=TENANT, actor_id=ACTOR, limit=2)
        self.assertEqual([x["status"] for x in results], ["worker_error", "settled"])
        self.assertEqual(len(runtime.calls), 1)

    def test_actual_cost_above_reservation_is_left_to_db_review_gate(self):
        store = FakeStore(final_status="needs_review")
        self.call(self.coordinator(store, FakeRuntime(receipt(actual_cost_minor=9999))))
        self.assertEqual(store.finalizations[0]["actual_cost_minor"], 9999)


if __name__ == "__main__":
    unittest.main()
