import base64
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "secure-runtime" / "src"))
sys.path.insert(0, str(ROOT / "services" / "identity" / "src"))

from cognito_verifier import CognitoAccessTokenVerifier
from aws_secrets_manager import AWSSecretsManagerHMACKeyProvider
from security import PolicyDenied


class CognitoVerifierTests(unittest.TestCase):
    def setUp(self):
        self.claims = {
            "iss": "https://cognito-idp.us-east-1.amazonaws.com/us-east-1_example",
            "sub": "external-subject",
            "token_use": "access",
            "client_id": "axis-staging-client",
            "scope": "axis-battery/read axis-battery/assess",
            "iat": 1000,
            "exp": 2000,
        }
        self.calls = []
        self.verifier = CognitoAccessTokenVerifier(
            issuer=self.claims["iss"],
            app_client_id="axis-staging-client",
            jwks_verifier=lambda token, algs: (self.calls.append((token, algs)) or dict(self.claims)),
            required_scopes=("axis-battery/read",),
        )

    def test_valid_access_token_maps_client_id_to_audience(self):
        result = self.verifier("signed.jwt.token", ("RS256",))
        self.assertEqual(result["aud"], "axis-staging-client")
        self.assertEqual(self.calls, [("signed.jwt.token", ("RS256",))])

    def test_id_token_rejected(self):
        self.claims["token_use"] = "id"
        with self.assertRaises(PolicyDenied):
            self.verifier("signed.jwt.token", ("RS256",))

    def test_wrong_client_rejected(self):
        self.claims["client_id"] = "other-client"
        with self.assertRaises(PolicyDenied):
            self.verifier("signed.jwt.token", ("RS256",))

    def test_wrong_issuer_rejected(self):
        self.claims["iss"] = "https://evil.invalid"
        with self.assertRaises(PolicyDenied):
            self.verifier("signed.jwt.token", ("RS256",))

    def test_missing_required_scope_rejected(self):
        self.claims["scope"] = "axis-battery/read"
        self.verifier._required_scopes = frozenset(("axis-battery/read", "axis-battery/write"))
        with self.assertRaises(PolicyDenied):
            self.verifier("signed.jwt.token", ("RS256",))

    def test_signature_failure_is_denied(self):
        broken = CognitoAccessTokenVerifier(
            issuer=self.claims["iss"], app_client_id="axis-staging-client",
            jwks_verifier=lambda token, algs: (_ for _ in ()).throw(ValueError("bad signature")),
        )
        with self.assertRaises(PolicyDenied):
            broken("bad", ("RS256",))


class FakeSecretsManager:
    def __init__(self, payload):
        self.payload = payload
        self.calls = 0

    def get_secret_value(self, *, SecretId):
        self.calls += 1
        return {"SecretString": json.dumps(self.payload)}


class SecretsManagerProviderTests(unittest.TestCase):
    def setUp(self):
        self.now = 10.0
        self.key = b"x" * 32
        self.payload = {
            "key_id": "axis-stage-v1",
            "status": "ACTIVE",
            "secret_base64": base64.b64encode(self.key).decode("ascii"),
        }
        self.client = FakeSecretsManager(self.payload)
        self.provider = AWSSecretsManagerHMACKeyProvider(
            client=self.client,
            secret_arn="arn:aws:secretsmanager:us-east-1:123456789012:secret:axis-stage",
            cache_ttl_seconds=30,
            clock=lambda: self.now,
        )

    def test_returns_valid_hmac_key(self):
        self.assertEqual(self.provider(), ("axis-stage-v1", self.key))

    def test_caches_secret_within_ttl(self):
        self.provider()
        self.provider()
        self.assertEqual(self.client.calls, 1)

    def test_refreshes_after_ttl(self):
        self.provider()
        self.now += 31
        self.provider()
        self.assertEqual(self.client.calls, 2)

    def test_invalidate_forces_refresh(self):
        self.provider()
        self.provider.invalidate()
        self.provider()
        self.assertEqual(self.client.calls, 2)

    def test_revoked_key_denied(self):
        self.payload["status"] = "REVOKED"
        with self.assertRaises(PolicyDenied):
            self.provider()

    def test_short_key_denied(self):
        self.payload["secret_base64"] = base64.b64encode(b"short").decode("ascii")
        with self.assertRaises(PolicyDenied):
            self.provider()

    def test_malformed_secret_denied(self):
        self.payload["secret_base64"] = "not-base64"
        with self.assertRaises(PolicyDenied):
            self.provider()


if __name__ == "__main__":
    unittest.main()
