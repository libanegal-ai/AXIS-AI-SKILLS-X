import sys
import unittest
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for path in ("services/infrastructure-dependency-graph/src","services/infrastructure-connectors/src","services/infrastructure-resilience-api/src","services/infrastructure-intelligence/src"):
 sys.path.insert(0,str(ROOT/path))
from connectors import ReadOnlyConnectorGateway,SourceGrant
from api import InfrastructureResilienceReadAPI
from pipeline import InfrastructureIntelligencePipeline,InfrastructurePipelineError

TENANT_REF="tenant-ref-a"
TENANT_ID="123e4567-e89b-42d3-a456-426614174000"
class MemoryStore:
 def __init__(self): self.graph=None;self.events={}
 def load_snapshot(self,*,tenant_id):
  return self.graph if self.graph and self.graph["tenant_ref"]==tenant_id else None
 def save_snapshot(self,*,tenant_id,graph):
  if graph["tenant_ref"]!=tenant_id: raise ValueError("tenant mismatch")
  if self.graph and self.graph["graph_sha256"]==graph["graph_sha256"]: return False
  self.graph=graph;return True
 def persist_once(self,tenant_ref,source_ref,key,event):
  k=(tenant_ref,source_ref,key)
  if k in self.events:return False
  self.events[k]=event;return True

class EndToEndTests(unittest.TestCase):
 def setUp(self):
  self.store=MemoryStore()
  self.principal={"tenant_ref":TENANT_REF,"tenant_id":TENANT_ID,"actor_id":"actor-1","scopes":["infrastructure:ingest","infrastructure:publish","infrastructure:read"]}
  resolver=lambda request:self.principal
  grant=SourceGrant(TENANT_REF,"bms-1","BMS",frozenset({"asset-1"}),frozenset({"telemetry.snapshot"}))
  gateway=ReadOnlyConnectorGateway(grant_resolver=lambda tenant,source:grant,signature_verifier=lambda envelope:envelope.get("signature")=="valid",persist_once=self.store.persist_once,clock=lambda:datetime(2026,12,24,tzinfo=timezone.utc))
  self.pipeline=InfrastructureIntelligencePipeline(principal_resolver=resolver,connector_gateway=gateway,graph_store=self.store,tenant_uuid_resolver=lambda ref:TENANT_ID if ref==TENANT_REF else None)
  self.api=InfrastructureResilienceReadAPI(principal_resolver=lambda req:{"tenant_id":self.principal["tenant_id"],"actor_id":"actor-1","scopes":["infrastructure:read"]},graph_store=self.store)
 def event(self):
  return {"tenant_ref":TENANT_REF,"source_ref":"bms-1","event_id":"evt-1","idempotency_key":"idem-1","event_type":"telemetry.snapshot","asset_ref":"asset-1","observed_at":"2026-12-24T00:00:00Z","payload":{"temperature_c":21.5},"signature":"valid"}
 def test_authorised_event_ingestion_and_persistence(self):
  receipt=self.pipeline.ingest_event({"event":self.event()})
  self.assertEqual(receipt.status,"ACCEPTED_FOR_REVIEW")
  self.assertEqual(len(self.store.events),1)
  self.assertTrue(receipt.human_review_required)
  self.assertFalse(receipt.operational_action_issued)
 def test_duplicate_event_is_not_reprocessed(self):
  self.pipeline.ingest_event({"event":self.event()})
  with self.assertRaisesRegex(ValueError,"duplicate or conflicting"):
   self.pipeline.ingest_event({"event":self.event()})
  self.assertEqual(len(self.store.events),1)
 def test_publish_snapshot_then_read_through_api(self):
  records=[
   {"tenant_ref":TENANT_ID,"asset_ref":"clinic","depends_on":[{"asset_ref":"grid","evidence_ref":"e1","dependency_type":"electricity"}],"evidence_refs":["e1"],"recovery_evidence_refs":["r1"]},
   {"tenant_ref":TENANT_ID,"asset_ref":"grid","depends_on":[],"evidence_refs":["e2"]}
  ]
  result=self.pipeline.publish_dependency_snapshot({"action":"publish"},records)
  self.assertTrue(result["persisted"])
  response=self.api.handle({"method":"GET","path":"/v1/infrastructure/resilience/summary"})
  self.assertEqual(response["status"],200)
  self.assertEqual(response["body"]["asset_count"],2)
  self.assertEqual(response["body"]["recovery_evidence_reference_coverage"],0.5)
 def test_ingest_requires_scope(self):
  self.principal={**self.principal,"scopes":["infrastructure:read"]}
  with self.assertRaisesRegex(InfrastructurePipelineError,"ingest_scope"):
   self.pipeline.ingest_event({"event":self.event()})
 def test_publish_rejects_cross_tenant_records(self):
  records=[{"tenant_ref":"tenant-b","asset_ref":"x","depends_on":[],"evidence_refs":["e"]}]
  with self.assertRaisesRegex(ValueError,"tenant scope mismatch"):
   self.pipeline.publish_dependency_snapshot({},records)
 def test_read_api_does_not_disclose_other_tenant(self):
  self.store.graph={"tenant_ref":"other","nodes":["x"],"edges":[]}
  response=self.api.handle({"method":"GET","path":"/v1/infrastructure/resilience/summary"})
  self.assertEqual(response["status"],404)

if __name__=="__main__":unittest.main()
