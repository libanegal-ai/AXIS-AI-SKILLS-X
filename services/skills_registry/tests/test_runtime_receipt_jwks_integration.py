import base64
import json
import sys
import unittest
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "identity" / "src"))
sys.path.insert(0, str(ROOT / "services" / "skills_registry" / "src"))

from jwks_verifier import RS256JWKSVerifier
from runtime_receipts import RuntimeReceiptError, SignedRuntimeReceiptInspector


TENANT = "11111111-1111-4111-8111-111111111111"
ACTOR = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
KEY = "axis-recovery-key-001"


def b64(value):
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def segment(value):
    return b64(json.dumps(value, separators=(",", ":")).encode("utf-8"))


def jwk(private_key, kid="runtime-k1"):
    numbers = private_key.public_key().public_numbers()
    return {
        "kty": "RSA", "use": "sig", "alg": "RS256", "kid": kid,
        "n": b64(numbers.n.to_bytes((numbers.n.bit_length() + 7) // 8, "big")),
        "e": b64(numbers.e.to_bytes((numbers.e.bit_length() + 7) // 8, "big")),
    }


def signed_receipt(private_key, overrides=None):
    header = segment({"alg": "RS256", "kid": "runtime-k1", "typ": "JWT"})
    claims = {
        "iss": "https://runtime.example.test",
        "aud": "axis-skills-recovery",
        "iat": 1000, "exp": 1300, "jti": "receipt-unique-001",
        "typ": "axis-runtime-receipt",
        "tenant_id": TENANT, "actor_id": ACTOR,
        "idempotency_key": KEY, "status": "succeeded",
        "actual_cost_minor": 12, "result_sha256": "a" * 64,
        "execution_id": "runtime-operation-001",
    }
    claims.update(overrides or {})
    payload = segment(claims)
    signing_input = (header + "." + payload).encode("ascii")
    signature = private_key.sign(
        signing_input, padding.PKCS1v15(), hashes.SHA256())
    return header + "." + payload + "." + b64(signature)


class RuntimeReceiptJWKSIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.document = {"keys": [jwk(self.key)]}
        self.now = 1100
        self.token = signed_receipt(self.key)
        self.inspector = self.make_inspector()

    def make_inspector(self):
        verifier = RS256JWKSVerifier(
            jwks_uri="https://runtime.example.test/.well-known/jwks.json",
            fetch_json=lambda uri: self.document,
            cache_ttl_seconds=30,
            clock=lambda: self.now,
        )
        return SignedRuntimeReceiptInspector(
            lookup_existing_operation=lambda **kwargs: {"receipt_jwt": self.token},
            verify_jwt=verifier,
            issuer="https://runtime.example.test",
            audience="axis-skills-recovery",
            clock=lambda: self.now,
        )

    def test_real_rs256_signature_and_claims_are_verified(self):
        result = self.inspector.lookup(
            tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)
        self.assertTrue(result["verified"])
        self.assertEqual(result["execution_id"], "runtime-operation-001")

    def test_wrong_signing_key_is_rejected(self):
        self.token = signed_receipt(self.other_key)
        with self.assertRaises(RuntimeReceiptError):
            self.inspector.lookup(
                tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)

    def test_unknown_kid_is_rejected_after_jwks_refresh(self):
        self.document = {"keys": [jwk(self.other_key, "other-key")]}
        with self.assertRaises(RuntimeReceiptError):
            self.inspector.lookup(
                tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)

    def test_signed_but_wrong_tenant_claim_is_rejected(self):
        self.token = signed_receipt(self.key, {"tenant_id": "wrong-tenant"})
        self.inspector = self.make_inspector()
        with self.assertRaises(RuntimeReceiptError):
            self.inspector.lookup(
                tenant_id=TENANT, actor_id=ACTOR, idempotency_key=KEY)


if __name__ == "__main__":
    unittest.main()
