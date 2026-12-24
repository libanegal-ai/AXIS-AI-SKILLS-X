import unittest

from recovery_worker_service import RecoveryWorkerService, RecoveryWorkerServiceError

TENANT = "11111111-1111-4111-8111-111111111111"
ACTOR = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"


class Coordinator:
    def __init__(self, results=None, error=None):
        self.results = results or []
        self.error = error
        self.calls = []

    def recover_pending(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return self.results


class IdentitySource:
    def __init__(self, rows):
        self.rows = rows
        self.limits = []

    def list_due_identities(self, *, limit):
        self.limits.append(limit)
        return self.rows


class RecoveryWorkerServiceTests(unittest.TestCase):
    def test_run_once_processes_unique_tenant_actor_pairs(self):
        source = IdentitySource([
            {"tenant_id": TENANT, "actor_id": ACTOR},
            {"tenant_id": TENANT, "actor_id": ACTOR},
        ])
        coordinator = Coordinator([
            {"status": "settled"}, {"status": "needs_review"},
            {"status": "busy"}, {"status": "unexpected"},
        ])
        metrics = []
        worker = RecoveryWorkerService(
            coordinator=coordinator, identity_source=source, metrics=metrics.append)
        result = worker.run_once()
        self.assertEqual(result, {
            "identities": 1, "cases": 4, "settled": 1,
            "needs_review": 1, "busy": 1, "worker_error": 1,
        })
        self.assertEqual(len(coordinator.calls), 1)
        self.assertEqual(source.limits, [50])
        self.assertEqual(metrics[-1]["event"], "recovery.batch_completed")

    def test_bad_identity_does_not_starve_valid_identity(self):
        source = IdentitySource([
            {"tenant_id": "bad", "actor_id": ACTOR},
            {"tenant_id": TENANT, "actor_id": ACTOR},
        ])
        coordinator = Coordinator([{"status": "settled"}])
        metrics = []
        worker = RecoveryWorkerService(
            coordinator=coordinator, identity_source=source, metrics=metrics.append)
        result = worker.run_once()
        self.assertEqual(result["settled"], 1)
        self.assertEqual(result["worker_error"], 1)
        self.assertEqual(len(coordinator.calls), 1)

    def test_identity_source_failure_fails_closed(self):
        class Broken:
            def list_due_identities(self, *, limit):
                raise TimeoutError("control plane unavailable")
        worker = RecoveryWorkerService(
            coordinator=Coordinator(), identity_source=Broken(), metrics=lambda _: None)
        with self.assertRaises(TimeoutError):
            worker.run_once()

    def test_oversized_identity_batch_rejected(self):
        source = IdentitySource([{"tenant_id": TENANT, "actor_id": ACTOR}] * 51)
        worker = RecoveryWorkerService(
            coordinator=Coordinator(), identity_source=source, metrics=lambda _: None)
        with self.assertRaises(RecoveryWorkerServiceError):
            worker.run_once()

    def test_batch_limits_are_bounded(self):
        for kwargs in (
            {"max_identities_per_run": 0},
            {"max_identities_per_run": 101},
            {"cases_per_identity": 0},
            {"cases_per_identity": 101},
            {"cases_per_identity": True},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    RecoveryWorkerService(
                        coordinator=Coordinator(), identity_source=IdentitySource([]),
                        metrics=lambda _: None, **kwargs)

    def test_worker_has_no_execution_capability(self):
        worker = RecoveryWorkerService(
            coordinator=Coordinator(), identity_source=IdentitySource([]),
            metrics=lambda _: None)
        self.assertFalse(hasattr(worker, "execute"))
        self.assertFalse(hasattr(worker, "dispatch"))


if __name__ == "__main__":
    unittest.main()
