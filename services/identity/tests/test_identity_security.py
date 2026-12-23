import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
from oidc_context import OIDCConfig,authenticate_bearer_token
from authorization import AuthorizationRequest,authorize
from audit import AuditContext,PostgresAuditSink,safe_audit_payload
from security import PolicyDenied

class IdentitySecurityTests(unittest.TestCase):
 def setUp(self):
  self.config=OIDCConfig("https://issuer.example.invalid","axis-api",("RS256",),30,900,"axis-web-client")
  self.claims={"iss":self.config.issuer,"aud":["axis-api"],"sub":"account-001","iat":9900,"exp":10800,"auth_time":9950,"scope":"mobility:read mobility:assess","amr":["pwd","mfa"]}
  self.member={"account_id":"account-001","tenant_id":"tenant-alpha","status":"active","roles":["tenant:analyst"],"data_classes":["public","internal"]}
  self.verifier=lambda token,algs:dict(self.claims)
  self.lookup=lambda account,tenant:dict(self.member) if (account,tenant)==("account-001","tenant-alpha") else None
  self.permissions=lambda account,tenant:["mobility.read","mobility.assess"]
 def principal(self):
  return authenticate_bearer_token(token="opaque",verifier=self.verifier,config=self.config,requested_tenant_id="tenant-alpha",request_id="REQ-001",correlation_id="CORR-001",environment="test",membership_lookup=self.lookup,permission_lookup=self.permissions,now=10000)
 def test_valid_oidc_and_membership_bind_context(self):
  p=self.principal(); self.assertEqual(p.context.tenant_id,"tenant-alpha"); self.assertTrue(p.mfa_authenticated)
 def test_tenant_claim_cannot_override_host_selected_tenant(self):
  self.claims["tenant_id"]="tenant-beta"; self.assertEqual(self.principal().tenant_id,"tenant-alpha")
 def test_signature_verifier_failure_denied(self):
  with self.assertRaises(PolicyDenied):
   authenticate_bearer_token(token="opaque",verifier=lambda t,a:(_ for _ in ()).throw(ValueError()),config=self.config,requested_tenant_id="tenant-alpha",request_id="R",correlation_id="C",environment="test",membership_lookup=self.lookup,permission_lookup=self.permissions,now=10000)
 def test_issuer_mismatch_denied(self):
  self.claims["iss"]="https://evil.invalid"
  with self.assertRaises(PolicyDenied): self.principal()
 def test_audience_mismatch_denied(self):
  self.claims["aud"]=["other"]
  with self.assertRaises(PolicyDenied): self.principal()
 def test_authorized_party_mismatch_denied(self):\n  self.claims["azp"]="other-client"\n  with self.assertRaises(PolicyDenied): self.principal()\n def test_authorized_party_match_allowed(self):\n  self.claims["azp"]="axis-web-client"; self.assertEqual(self.principal().account_id,"account-001")\n def test_expired_token_denied(self):
  self.claims["exp"]=9900
  with self.assertRaises(PolicyDenied): self.principal()
 def test_inactive_membership_denied(self):
  self.member["status"]="suspended"
  with self.assertRaises(PolicyDenied): self.principal()
 def test_membership_binding_mismatch_denied(self):
  self.member["tenant_id"]="tenant-beta"
  with self.assertRaises(PolicyDenied): self.principal()
 def test_missing_scope_denied(self):
  self.claims["scope"]=""
  with self.assertRaises(PolicyDenied): self.principal()
 def test_matching_rbac_abac_allowed(self):
  p=self.principal(); req=AuthorizationRequest("mobility.assess","tenant-alpha","mobility.assess","internal","test",True)
  self.assertTrue(authorize(p,req,now=10000))
 def test_cross_tenant_denied(self):
  p=self.principal(); req=AuthorizationRequest("read","tenant-beta","mobility.read","internal","test")
  with self.assertRaises(PolicyDenied): authorize(p,req,now=10000)
 def test_missing_permission_denied(self):
  p=self.principal(); req=AuthorizationRequest("delete","tenant-alpha","mobility.delete","internal","test")
  with self.assertRaises(PolicyDenied): authorize(p,req,now=10000)
 def test_mfa_required_denied(self):
  self.claims["amr"]=["pwd"]; p=self.principal()
  with self.assertRaises(PolicyDenied): authorize(p,AuthorizationRequest("admin","tenant-alpha","mobility.assess","internal","test",True),now=10000)
 def test_stale_authentication_requires_step_up(self):
  p=self.principal()
  with self.assertRaises(PolicyDenied): authorize(p,AuthorizationRequest("admin","tenant-alpha","mobility.assess","internal","test",False,10),now=10000)
 def test_audit_payload_rejects_credentials(self):
  with self.assertRaises(ValueError): safe_audit_payload({"access_token":"never-store"})
 def test_audit_sink_uses_parameterized_sql(self):
  calls=[]; sink=PostgresAuditSink(lambda sql,params:calls.append((sql,params)) or {"id":"evt"})
  self.assertEqual(sink.append(AuditContext("tenant-alpha","account-001","REQ-1","CORR-1"),"identity.login.success",{"outcome":"ok"})["id"],"evt")
  self.assertIn("%s",calls[0][0]); self.assertEqual(len(calls[0][1]),6)

if __name__=="__main__": unittest.main()
