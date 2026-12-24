import sys,unittest
from pathlib import Path
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parents[3]
for p in ("services/secure-runtime/src","services/identity/src","services/infrastructure-persistence/src","services/infrastructure-intelligence/src","services/infrastructure-connectors/src","services/infrastructure-dependency-graph/src","services/infrastructure-resilience-api/src","services/asset_registry/src","services/skills_registry/src","services/product_catalog_api/src","services/infrastructure-http-host/src","services/product_surface_gateway/src","services/production_readiness/src"):
 sys.path.insert(0,str(ROOT/p))
from composition import build_infrastructure_wsgi_app
from signed_context import SignedTenantContext
TENANT="123e4567-e89b-42d3-a456-426614174000"
class ConnectorGateway:
 def ingest(self,*a,**k):raise AssertionError("not called in composition test")
class CompositionTests(unittest.TestCase):
 def test_builder_shares_principal_resolver_and_signed_actor_context(self):
  @contextmanager
  def base(*,tenant_id):yield object()
  resolver=lambda request:{"tenant_ref":TENANT,"tenant_id":TENANT,"actor_id":"123e4567-e89b-42d3-a456-426614174001","scopes":["infrastructure:read"]}
  app=build_infrastructure_wsgi_app(principal_resolver=resolver,base_transaction_factory=base,
   signer=SignedTenantContext(active_key_provider=lambda:("test-key",b"x"*32)),
   connector_gateway=ConnectorGateway(),tenant_uuid_resolver=lambda ref:TENANT)
  self.assertIs(app._principal_resolver,resolver)
  self.assertIs(app._pipeline._principal_resolver,resolver)
  self.assertIs(app._api._principal_resolver,resolver)
  self.assertIsNotNone(app._actor_context)
  self.assertIsNotNone(app._asset_catalog_api)
  self.assertIsNotNone(app._skills_catalog_api)
  self.assertIsNotNone(app._evidence_catalog_api)
if __name__=="__main__":unittest.main()
