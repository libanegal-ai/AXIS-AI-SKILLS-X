import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
from request_gateway import OIDCRequestPrincipalResolver
from oidc_context import OIDCConfig
from security import PolicyDenied

class RequestGatewayTests(unittest.TestCase):
 def setUp(self):
  self.now=10000;self.config=OIDCConfig("https://issuer.invalid","axis-api",("RS256",),30,900,"axis-web")
  self.claims={"iss":self.config.issuer,"aud":"axis-api","sub":"subject","iat":9900,"exp":11000,"auth_time":9950,"scope":"infrastructure:read infrastructure:ingest infrastructure:publish assets:read skills:catalogue:read evidence:read","amr":["pwd","mfa"]}
  self.member={"account_id":"123e4567-e89b-42d3-a456-426614174001","tenant_id":"123e4567-e89b-42d3-a456-426614174000","status":"active","tenant_status":"active","account_status":"active","roles":["operator"],"data_classes":["internal"]}
  self.resolver=OIDCRequestPrincipalResolver(config=self.config,verifier=lambda t,a:self.claims,
   account_lookup=lambda i,s:{"issuer":i,"subject":s,"account_id":self.member["account_id"],"status":"active"},
   membership_lookup=lambda a,t:self.member if t==self.member["tenant_id"] else None,
   permission_lookup=lambda a,t:["infrastructure:read","infrastructure:ingest","infrastructure:publish","assets:read","skills:catalogue:read","evidence:read"],
   environment="test",clock=lambda:self.now,request_id_factory=lambda:"req-1")
 def request(self,path="/v1/infrastructure/resilience/summary",method="GET",**headers):
  return {"path":path,"method":method,"environ":{"HTTP_AUTHORIZATION":"Bearer token","HTTP_X_AXIS_TENANT_ID":self.member["tenant_id"],**headers}}
 def test_verified_principal_has_authoritative_tenant(self):
  p=self.resolver(self.request());self.assertEqual(p["tenant_id"],self.member["tenant_id"]);self.assertEqual(p["actor_id"],self.member["account_id"])
 def test_tenant_claim_does_not_override_membership(self):
  self.claims["tenant_id"]="tenant-attacker"
  self.assertEqual(self.resolver(self.request())["tenant_id"],self.member["tenant_id"])
 def test_missing_bearer_denied(self):
  r=self.request();r["environ"]["HTTP_AUTHORIZATION"]=""
  with self.assertRaises(PolicyDenied):self.resolver(r)
 def test_missing_tenant_denied(self):
  r=self.request();r["environ"].pop("HTTP_X_AXIS_TENANT_ID")
  with self.assertRaises(PolicyDenied):self.resolver(r)
 def test_cross_tenant_denied(self):
  r=self.request();r["environ"]["HTTP_X_AXIS_TENANT_ID"]="123e4567-e89b-42d3-a456-426614174099"
  with self.assertRaises(PolicyDenied):self.resolver(r)
 def test_permission_denied(self):
  self.resolver.permission_lookup=lambda a,t:["infrastructure:read"]
  with self.assertRaises(PolicyDenied):self.resolver(self.request("/v1/infrastructure/events","POST"))
 def test_publish_requires_mfa(self):
  self.claims["amr"]=["pwd"]
  with self.assertRaises(PolicyDenied):self.resolver(self.request("/v1/infrastructure/graph-snapshots","POST"))
 def test_publish_requires_recent_authentication(self):
  self.claims["auth_time"]=9000
  with self.assertRaises(PolicyDenied):self.resolver(self.request("/v1/infrastructure/graph-snapshots","POST"))
 def test_asset_and_skill_catalogue_routes_require_authoritative_permissions(self):
  self.assertEqual(self.resolver(self.request("/v1/assets"))["tenant_id"],self.member["tenant_id"])
  self.assertEqual(self.resolver(self.request("/v1/skills"))["tenant_id"],self.member["tenant_id"])
  self.assertEqual(self.resolver(self.request("/v1/evidence"))["tenant_id"],self.member["tenant_id"])
  self.resolver.permission_lookup=lambda a,t:["infrastructure:read"]
  with self.assertRaises(PolicyDenied):self.resolver(self.request("/v1/assets"))
 def test_wrong_method_denied(self):
  with self.assertRaises(PolicyDenied):self.resolver(self.request(method="POST"))
if __name__=="__main__":unittest.main()
