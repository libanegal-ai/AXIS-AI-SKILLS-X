import unittest

from runtime_receipts import RuntimeReceiptError, SignedRuntimeReceiptInspector

TENANT = "11111111-1111-4111-8111-111111111111"
ACTOR = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
KEY = "axis-recovery-key-001"


def claims(**changes):
    value = {
        "iss": "https://runtime.example.test",
        "aud": "axis-skills-recovery",
        "iat": 1000,
        "exp": 1300,
        "jti": "receipt-unique-001",
        "typ": "axis-runtime-receipt",
        "tenant_id": TENANT,
        "actor_id": ACTOR,
        "idempotency_key": KEY,
        "status": "succeeded",
        "actual_cost_minor": 12,
        "result_sha256": "a" * 64,
        "execution_id": "runtime-operation-001",
    }
    value.update(changes)
    return value


class RuntimeReceiptTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.document = {"receipt_jwt": "signed.jwt.token"}
        self.claim_set = claims()
        self.inspector = SignedRuntimeReceiptInspector(
            lookup_existing_operation=self.lookup,
            verify_jwt=self.verify,
            issuer="https://runtime.example.test",
            audience="axis-skills-recovery",
            clock=lambda: 1100,
        )

    def lookup(self, **kwargs):
        self.calls.append(kwargs)
        return self.document

    def verify(self, token, algorithms):
        self.assertEqual(token, "signed.jwt.token")
        self.assertEqual(algorithms, ("RS256",))
        return self.claim_set

    def test_valid_signed_receipt_returns_only_allowlisted_claims(self):
        result = self.inspector.lookup(
            tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)
        self.assertEqual(result["verified"], True)
        self.assertEqual(result["execution_id"], "runtime-operation-001")
        self.assertEqual(set(result), {
            "verified", "tenant_id", "actor_id", "idempotency_key",
            "status", "actual_cost_minor", "result_sha256", "execution_id",
        })
        self.assertEqual(len(self.calls), 1)

    def test_missing_operation_returns_none(self):
        self.document = None
        self.assertIsNone(self.inspector.lookup(
            tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY))

    def test_wrong_tenant_actor_or_idempotency_binding_rejected(self):
        for field in ("tenant_id", "actor_id", "idempotency_key"):
            with self.subTest(field=field):
                self.claim_set = claims(**{field: "wrong-binding"})
                with self.assertRaises(RuntimeReceiptError):
                    self.inspector.lookup(
                        tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)

    def test_wrong_issuer_audience_and_token_type_rejected(self):
        for field, value in (
            ("iss", "https://attacker.invalid"),
            ("aud", "other-service"),
            ("typ", "access-token"),
        ):
            with self.subTest(field=field):
                self.claim_set = claims(**{field: value})
                with self.assertRaises(RuntimeReceiptError):
                    self.inspector.lookup(
                        tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)

    def test_expired_future_and_overlong_receipts_rejected(self):
        for changes in (
            {"iat": 700, "exp": 999},
            {"iat": 1200, "exp": 1400},
            {"iat": 1000, "nbf": 1200, "exp": 1400},
            {"iat": 1000, "exp": 3000},
        ):
            with self.subTest(changes=changes):
                self.claim_set = claims(**changes)
                with self.assertRaises(RuntimeReceiptError):
                    self.inspector.lookup(
                        tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)

    def test_malformed_status_cost_digest_and_execution_id_rejected(self):
        for changes in (
            {"status": "running"},
            {"actual_cost_minor": True},
            {"actual_cost_minor": -1},
            {"result_sha256": "not-a-hash"},
            {"execution_id": ""},
        ):
            with self.subTest(changes=changes):
                self.claim_set = claims(**changes)
                with self.assertRaises(RuntimeReceiptError):
                    self.inspector.lookup(
                        tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)

    def test_unsigned_or_oversized_transport_response_rejected(self):
        for response in ({}, {"receipt_jwt": "x" * 16385}, []):
            with self.subTest(response_type=type(response).__name__):
                self.document = response
                with self.assertRaises(RuntimeReceiptError):
                    self.inspector.lookup(
                        tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)

    def test_verifier_failure_is_fail_closed_without_detail_leak(self):
        def fail(*args):
            raise RuntimeError("private key/provider detail")
        inspector = SignedRuntimeReceiptInspector(
            lookup_existing_operation=self.lookup,
            verify_jwt=fail,
            issuer="https://runtime.example.test",
            audience="axis-skills-recovery",
            clock=lambda: 1100,
        )
        with self.assertRaisesRegex(RuntimeReceiptError, "verification failed") as error:
            inspector.lookup(tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)
        self.assertNotIn("private key", str(error.exception))

    def test_audience_array_is_supported_but_must_be_strings(self):
        self.claim_set = claims(aud=["other", "axis-skills-recovery"])
        result = self.inspector.lookup(
            tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)
        self.assertTrue(result["verified"])
        self.claim_set = claims(aud=["axis-skills-recovery", 123])
        with self.assertRaises(RuntimeReceiptError):
            self.inspector.lookup(
                tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)

    def test_no_dispatch_capability_is_exposed(self):
        self.assertFalse(hasattr(self.inspector, "execute"))
        self.assertFalse(hasattr(self.inspector, "dispatch"))


if __name__ == "__main__":
    unittest.main()
