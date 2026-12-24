"""End-to-end authentication, authorization, signed RLS context and read path test."""
import sys,unittest,json,base64,io
from pathlib import Path
from contextlib import contextmanager
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives import hashes
ROOT=Path(__file__).resolve().parents[3]
for p in ("services/secure-runtime/src","services/identity/src","services/infrastructure-persistence/src","services/infrastructure-intelligence/src","services/infrastructure-connectors/src","services/infrastructure-dependency-graph/src","services/infrastructure-resilience-api/src","services/infrastructure-http-host/src"):
 sys.path.insert(0,str(ROOT/p))
from jwks_verifier import RS256JWKSVerifier
from oidc_context import OIDCConfig
from request_gateway import OIDCRequestPrincipalResolver
from signed_context import SignedTenantContext
from composition import build_infrastructure_wsgi_app

TENANT="123e4567-e89b-42d3-a456-426614174000"
ACTOR="123e4567-e89b-42d3-a456-426614174001"
ISSUER="https://issuer.axis.invalid"

def b64(v):return base64.urlsafe_b64encode(v).decode().rstrip("=")
def segment(v):return b64(json.dumps(v,separators=(",",":")).encode())

class Cursor:
 def __init__(self,graph):self.graph=graph;self.last=None;self.settings=[]
 def execute(self,sql,params):
  if "set_config" in sql:self.settings.append(params);self.last=None
  elif "SELECT graph_json" in sql:self.last=(self.graph,)
  else:raise AssertionError("unexpected SQL")
 def fetchone(self):value=self.last;self.last=None;return value
class Connection:
 def __init__(self,graph):self.cur=Cursor(graph)
 def cursor(self):return self.cur
class ConnectorGateway:
 def ingest(self,*a,**k):raise AssertionError("read path must not ingest")

class AuthenticatedInfrastructureE2ETests(unittest.TestCase):
 def test_rs256_to_authorised_tenant_rls_read_path(self):
  key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
  nums=key.public_key().public_numbers()
  jwks={"keys":[{"kty":"RSA","use":"sig","alg":"RS256","kid":"axis-key-1",
    "n":b64(nums.n.to_bytes((nums.n.bit_length()+7)//8,"big")),
    "e":b64(nums.e.to_bytes((nums.e.bit_length()+7)//8,"big"))}]}
  verifier=RS256JWKSVerifier(jwks_uri=ISSUER+"/jwks",fetch_json=lambda uri:jwks,cache_ttl_seconds=30)
  now=2000000000
  claims={"iss":ISSUER,"aud":"axis-api","sub":"external-user-1","iat":now-10,"exp":now+300,
   "auth_time":now-5,"scope":"infrastructure:read","amr":["pwd","mfa"]}
  header=segment({"alg":"RS256","kid":"axis-key-1","typ":"at+jwt"})
  payload=segment(claims)
  signing_input=(header+"."+payload).encode()
  token=header+"."+payload+"."+b64(key.sign(signing_input,padding.PKCS1v15(),hashes.SHA256()))
  membership={"account_id":ACTOR,"tenant_id":TENANT,"status":"active","tenant_status":"active",
   "account_status":"active","roles":["operator"],"data_classes":["internal"]}
  resolver=OIDCRequestPrincipalResolver(config=OIDCConfig(ISSUER,"axis-api",("RS256",),30,900),
   verifier=verifier,account_lookup=lambda iss,sub:{"issuer":iss,"subject":sub,"account_id":ACTOR,"status":"active"},
   membership_lookup=lambda account,tenant:membership if (account,tenant)==(ACTOR,TENANT) else None,
   permission_lookup=lambda account,tenant:["infrastructure:read"],environment="test",clock=lambda:now)
  graph={"tenant_ref":TENANT,"nodes":["asset-a"],"edges":[],"recovery_evidence":{"asset-a":["evidence-r1"]},
   "graph_sha256":"a"*64,"asset_count":1,"dependency_count":0}
  connections=[]
  @contextmanager
  def base_transaction_factory(*,tenant_id):
   self.assertEqual(tenant_id,TENANT)
   conn=Connection(graph);connections.append(conn)
   yield conn
  signer=SignedTenantContext(active_key_provider=lambda:("ci-test-key",b"z"*32))
  app=build_infrastructure_wsgi_app(principal_resolver=resolver,base_transaction_factory=base_transaction_factory,
   signer=signer,connector_gateway=ConnectorGateway(),tenant_uuid_resolver=lambda ref:TENANT if ref==TENANT else None)
  env={"REQUEST_METHOD":"GET","PATH_INFO":"/v1/infrastructure/resilience/summary","QUERY_STRING":"",
   "HTTP_AUTHORIZATION":"Bearer "+token,"HTTP_X_AXIS_TENANT_ID":TENANT}
  captured={}
  body=b"".join(app(env,lambda status,headers:captured.update(status=status,headers=dict(headers))))
  result=json.loads(body)
  self.assertTrue(captured["status"].startswith("200"))
  self.assertEqual(result["tenant_ref"],TENANT)
  self.assertEqual(result["asset_count"],1)
  self.assertEqual(len(connections),1)
  settings=connections[0].cur.settings
  self.assertEqual(len(settings),5)
  self.assertEqual({v[0] for v in settings},{"axis.tenant_id","axis.actor_id","axis.context_id","axis.context_key_id","axis.context_signature"})
  values={v[0]:v[1] for v in settings}
  self.assertEqual(values["axis.tenant_id"],TENANT)
  self.assertEqual(values["axis.actor_id"],ACTOR)

 def test_tampered_signature_is_rejected_before_read(self):
  key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
  nums=key.public_key().public_numbers()
  jwks={"keys":[{"kty":"RSA","use":"sig","alg":"RS256","kid":"axis-key-1",
   "n":b64(nums.n.to_bytes((nums.n.bit_length()+7)//8,"big")),"e":b64(nums.e.to_bytes((nums.e.bit_length()+7)//8,"big"))}]}
  verifier=RS256JWKSVerifier(jwks_uri=ISSUER+"/jwks",fetch_json=lambda uri:jwks)
  resolver=OIDCRequestPrincipalResolver(config=OIDCConfig(ISSUER,"axis-api",("RS256",)),verifier=verifier,
   account_lookup=lambda *a:None,membership_lookup=lambda *a:None,permission_lookup=lambda *a:[],
   environment="test",clock=lambda:2000000000)
  # A malformed signature is rejected by the cryptographic verifier before identity lookups.
  header=segment({"alg":"RS256","kid":"axis-key-1"})
  payload=segment({"iss":ISSUER,"aud":"axis-api","sub":"u","iat":1999999990,"exp":2000000300})
  bad=header+"."+payload+"."+b64(b"tampered")
  with self.assertRaises(Exception):
   resolver({"method":"GET","path":"/v1/infrastructure/resilience/summary",
    "environ":{"HTTP_AUTHORIZATION":"Bearer "+bad,"HTTP_X_AXIS_TENANT_ID":TENANT}})

if __name__=="__main__":unittest.main()
