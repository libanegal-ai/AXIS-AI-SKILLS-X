import io,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ("services/product_surface_gateway/src","services/infrastructure-http-host/src","services/infrastructure-intelligence/src","services/infrastructure-connectors/src","services/infrastructure-dependency-graph/src","services/infrastructure-resilience-api/src"):
 sys.path.insert(0,str(ROOT/p))
from wsgi_app import InfrastructureWSGIApp
from pipeline import InfrastructureIntelligencePipeline
from connectors import ReadOnlyConnectorGateway,SourceGrant
from api import InfrastructureResilienceReadAPI
from datetime import datetime,timezone

TENANT="tenant-http"
UUID="123e4567-e89b-42d3-a456-426614174000"
class Store:
 def __init__(self): self.graph=None;self.events={}
 def save_snapshot(self,*,tenant_id,graph): self.graph=graph;return True
 def load_snapshot(self,*,tenant_id): return self.graph if self.graph and self.graph["tenant_ref"]==tenant_id else None
 def persist_once(self,t,s,k,e):
  key=(t,s,k)
  if key in self.events:return False
  self.events[key]=e;return True

class WSGITests(unittest.TestCase):
 def setUp(self):
  self.store=Store()
  self.principal={"tenant_ref":TENANT,"tenant_id":UUID,"actor_id":"actor","scopes":["infrastructure:ingest","infrastructure:publish","infrastructure:read"]}
  resolver=lambda req:self.principal
  grant=SourceGrant(TENANT,"bms","BMS",frozenset({"asset"}),frozenset({"telemetry.snapshot"}))
  gateway=ReadOnlyConnectorGateway(grant_resolver=lambda t,s:grant,signature_verifier=lambda e:e.get("signature")=="valid",persist_once=self.store.persist_once,clock=lambda:datetime(2026,12,24,tzinfo=timezone.utc))
  self.pipeline=InfrastructureIntelligencePipeline(principal_resolver=resolver,connector_gateway=gateway,graph_store=self.store,tenant_uuid_resolver=lambda t:UUID)
  self.api=InfrastructureResilienceReadAPI(principal_resolver=lambda req:{"tenant_id":UUID,"actor_id":"actor","scopes":self.principal["scopes"]},graph_store=self.store)
  class Catalog:
   def __init__(self,name):self.name=name
   def handle(self,*,principal,query):
    return {"status":200,"body":{"items":[{"catalogue":self.name}],"tenant_ref":principal["tenant_id"]}}
  from gateway import ProductSurfaceGateway,SURFACES
  self.surface_calls=[]
  adapters={}
  for surface in SURFACES:
   def adapter(surface_id=surface.surface_id, **kw):
    self.surface_calls.append((surface_id,kw));return {"surface":surface_id}
   adapters[surface.backend_id]=adapter
  surface_gateway=ProductSurfaceGateway(adapters=adapters,audit=lambda event:True)
  self.principal={**self.principal,"scopes":self.principal["scopes"]+[s.permission for s in SURFACES]}
  self.app=InfrastructureWSGIApp(principal_resolver=resolver,pipeline=self.pipeline,resilience_api=self.api,
   surface_gateway=surface_gateway,
   asset_catalog_api=Catalog("assets"),skills_catalog_api=Catalog("skills"),evidence_catalog_api=Catalog("evidence"))
 def call(self,path,method="GET",body=None,query=""):
  raw=b"" if body is None else json.dumps(body).encode()
  env={"REQUEST_METHOD":method,"PATH_INFO":path,"QUERY_STRING":query,"CONTENT_TYPE":"application/json","CONTENT_LENGTH":str(len(raw)),"wsgi.input":io.BytesIO(raw)}
  captured={}
  def start(status,headers):captured.update(status=status,headers=dict(headers))
  result=b"".join(self.app(env,start))
  return captured,json.loads(result)
 def test_prometheus_metrics_endpoint_and_bounded_route_labels(self):
  self.call("/healthz")
  raw=b""
  env={"REQUEST_METHOD":"GET","PATH_INFO":"/metrics","QUERY_STRING":"","CONTENT_LENGTH":"0","wsgi.input":io.BytesIO(raw)}
  cap={}
  body=b"".join(self.app(env,lambda status,headers:cap.update(status=status,headers=dict(headers))))
  self.assertTrue(cap["status"].startswith("200"))
  self.assertIn("text/plain",cap["headers"]["Content-Type"])
  self.assertIn(b'axis_http_requests_total{route="health",status="200"} 1',body)
 def test_health(self):
  r,b=self.call("/healthz");self.assertTrue(r["status"].startswith("200"));self.assertEqual(b,{"status":"ok","mode":"process-liveness"})
 def test_readiness_fails_closed_without_dependency_checks(self):
  r,b=self.call("/readyz")
  self.assertTrue(r["status"].startswith("503"));self.assertEqual(b["reason"],"readiness_not_configured")
 def test_readiness_uses_injected_dependency_check(self):
  app=InfrastructureWSGIApp(principal_resolver=lambda req:self.principal,pipeline=self.pipeline,resilience_api=self.api,readiness_check=lambda:True)
  old=self.app;self.app=app
  r,b=self.call("/readyz");self.app=old
  self.assertTrue(r["status"].startswith("200"));self.assertEqual(b["status"],"ready")
 def test_event_ingestion_accepts_for_review(self):
  event={"tenant_ref":TENANT,"source_ref":"bms","event_id":"e1","idempotency_key":"i1","event_type":"telemetry.snapshot","asset_ref":"asset","observed_at":"2026-12-24T00:00:00Z","payload":{"v":1},"signature":"valid"}
  r,b=self.call("/v1/infrastructure/events","POST",{"event":event})
  self.assertTrue(r["status"].startswith("202"));self.assertTrue(b["human_review_required"])
 def test_snapshot_publish_then_read(self):
  records=[{"tenant_ref":UUID,"asset_ref":"asset","depends_on":[],"evidence_refs":["e"]}]
  r,b=self.call("/v1/infrastructure/graph-snapshots","POST",{"records":records})
  self.assertTrue(r["status"].startswith("201"))
  r,b=self.call("/v1/infrastructure/resilience/summary")
  self.assertTrue(r["status"].startswith("200"))
 def test_authenticated_asset_and_skill_catalogue_routes(self):
  r,b=self.call("/v1/assets")
  self.assertTrue(r["status"].startswith("200"));self.assertEqual(b["items"][0]["catalogue"],"assets")
  r,b=self.call("/v1/skills")
  self.assertTrue(r["status"].startswith("200"));self.assertEqual(b["items"][0]["catalogue"],"skills")
  r,b=self.call("/v1/evidence")
  self.assertTrue(r["status"].startswith("200"));self.assertEqual(b["items"][0]["catalogue"],"evidence")
 def test_all_twelve_surface_routes_use_tenant_bound_adapters(self):
  from gateway import SURFACES
  for surface in SURFACES:
   response,body=self.call("/v1/surfaces/"+surface.surface_id)
   self.assertTrue(response["status"].startswith("200"),(surface.surface_id,response))
   self.assertEqual(body["surface_id"],surface.surface_id)
  self.assertEqual(len(self.surface_calls),12)
 def test_surface_permission_is_required(self):
  self.principal={**self.principal,"scopes":[]}
  response,body=self.call("/v1/surfaces/assets")
  self.assertTrue(response["status"].startswith("403"))
 def test_rejects_oversize_body(self):
  env={"REQUEST_METHOD":"POST","PATH_INFO":"/v1/infrastructure/events","CONTENT_TYPE":"application/json","CONTENT_LENGTH":str(1048577),"wsgi.input":io.BytesIO(b"")}
  cap={};self.app(env,lambda s,h:cap.update(status=s,headers=dict(h)))
  self.assertTrue(cap["status"].startswith("413"))
 def test_rejects_non_json(self):
  env={"REQUEST_METHOD":"POST","PATH_INFO":"/v1/infrastructure/events","CONTENT_TYPE":"text/plain","CONTENT_LENGTH":"0","wsgi.input":io.BytesIO(b"")}
  cap={};body=b"".join(self.app(env,lambda s,h:cap.update(status=s,headers=dict(h))))
  self.assertTrue(cap["status"].startswith("415"))
 def test_read_requires_scope(self):
  self.principal={**self.principal,"scopes":[]}
  r,b=self.call("/v1/infrastructure/resilience/summary")
  self.assertTrue(r["status"].startswith("403"))

if __name__=="__main__":unittest.main()
