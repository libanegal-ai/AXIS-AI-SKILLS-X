import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
sys.path.insert(0,str(ROOT/"services"/"battery_api"/"src"))
from oidc_context import OIDCConfig
from oidc_auth import BatteryOIDCAuthenticator
from battery_api import BatteryPrincipal

TENANT="123e4567-e89b-42d3-a456-426614174000"
ACCOUNT="123e4567-e89b-42d3-a456-426614174001"
ISSUER="https://identity.example.test"

class OIDCAuthTests(unittest.TestCase):
    def build(self, *, tenant=TENANT, data_classes=("internal",), permissions=("battery.skills.execute",)):
        claims={"iss":ISSUER,"sub":"external-subject","aud":"axis-battery-api","exp":2000,"iat":900,"scope":"openid battery.skills.execute"}
        return BatteryOIDCAuthenticator(
            config=OIDCConfig(issuer=ISSUER,audience="axis-battery-api",allowed_algorithms=("RS256",)),
            verifier=lambda token,algorithms:claims,
            account_lookup=lambda issuer,subject:{"status":"active","account_id":ACCOUNT,"issuer":ISSUER,"subject":"external-subject"},
            membership_lookup=lambda account_id,requested:{"status":"active","tenant_status":"active","account_status":"active","account_id":ACCOUNT,"tenant_id":tenant,"roles":["member"],"data_classes":list(data_classes)},
            permission_lookup=lambda account_id,requested:list(permissions),
            environment="test",
            clock=lambda:1000,
        )

    def test_returns_authenticated_tenant_principal(self):
        auth=self.build()
        principal=auth("signed-token",TENANT,"request-1")
        self.assertIsInstance(principal,BatteryPrincipal)
        self.assertEqual(principal.tenant_id,TENANT)
        self.assertEqual(principal.actor_id,ACCOUNT)
        self.assertIn("battery.skills.execute",principal.permissions)

    def test_membership_tenant_mismatch_rejected(self):
        auth=self.build(tenant="123e4567-e89b-42d3-a456-426614174099")
        with self.assertRaises(Exception):
            auth("signed-token",TENANT,"request-1")

    def test_internal_data_classification_required(self):
        auth=self.build(data_classes=("public",))
        with self.assertRaises(PermissionError):
            auth("signed-token",TENANT,"request-1")

    def test_missing_permission_is_not_granted(self):
        auth=self.build(permissions=())
        principal=auth("signed-token",TENANT,"request-1")
        self.assertNotIn("battery.skills.execute",principal.permissions)

if __name__=="__main__":
    unittest.main()
