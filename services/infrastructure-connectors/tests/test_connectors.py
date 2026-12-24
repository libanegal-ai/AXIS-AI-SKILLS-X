import sys,unittest
from pathlib import Path
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from connectors import ConnectorRejected,SourceGrant,ReadOnlyConnectorGateway,build_event_envelope
class ConnectorGatewayTests(unittest.TestCase):
 def setUp(self):
  self.grant=SourceGrant("t1","src1","iot_readonly",frozenset({"asset1"}),frozenset({"asset.telemetry.snapshot"}))
  self.saved={}
  def persist(t,s,k,event):
   key=(t,s,k)
   if key in self.saved:return False
   self.saved[key]=event;return True
  self.gateway=ReadOnlyConnectorGateway(grant_resolver=lambda t,s:self.grant if (t,s)==("t1","src1") else None,signature_verifier=lambda e:e.get("signature")=="test-valid-signature",persist_once=persist,clock=lambda:datetime(2026,12,24,12,tzinfo=timezone.utc))
  self.event=build_event_envelope(tenant_ref="t1",source_ref="src1",event_id="evt1",idempotency_key="idem1",event_type="asset.telemetry.snapshot",asset_ref="asset1",observed_at="2026-12-24T11:00:00Z",payload={"temperature_c":22.5},signature="test-valid-signature")
 def test_accepts_authorised_readonly_event(self):
  r=self.gateway.ingest(self.event,authenticated_tenant_ref="t1");self.assertEqual(r.status,"ACCEPTED_FOR_REVIEW");self.assertTrue(r.human_review_required);self.assertFalse(r.operational_action_issued);self.assertEqual(len(r.payload_sha256),64)
 def test_rejects_cross_tenant(self):
  with self.assertRaisesRegex(ConnectorRejected,"tenant scope"):self.gateway.ingest(self.event,authenticated_tenant_ref="t2")
 def test_rejects_invalid_signature(self):
  x=dict(self.event,signature="bad")
  with self.assertRaisesRegex(ConnectorRejected,"signature"):self.gateway.ingest(x,authenticated_tenant_ref="t1")
 def test_rejects_unapproved_asset(self):
  x=dict(self.event,asset_ref="asset2")
  with self.assertRaisesRegex(ConnectorRejected,"outside source grant"):self.gateway.ingest(x,authenticated_tenant_ref="t1")
 def test_rejects_unapproved_event_type(self):
  x=dict(self.event,event_type="actuator.command")
  with self.assertRaisesRegex(ConnectorRejected,"event type"):self.gateway.ingest(x,authenticated_tenant_ref="t1")
 def test_rejects_duplicate_idempotency(self):
  self.gateway.ingest(self.event,authenticated_tenant_ref="t1")
  with self.assertRaisesRegex(ConnectorRejected,"idempotency"):self.gateway.ingest(self.event,authenticated_tenant_ref="t1")
 def test_rejects_timezone_naive_timestamp(self):
  x=dict(self.event,observed_at="2026-12-24T11:00:00")
  with self.assertRaisesRegex(ConnectorRejected,"timezone"):self.gateway.ingest(x,authenticated_tenant_ref="t1")
 def test_rejects_write_capable_grant(self):
  self.grant=SourceGrant("t1","src1","iot",frozenset({"asset1"}),frozenset({"asset.telemetry.snapshot"}),read_only=False)
  with self.assertRaisesRegex(ConnectorRejected,"not read-only"):self.gateway.ingest(self.event,authenticated_tenant_ref="t1")
 def test_rejects_extra_envelope_fields(self):
  x=dict(self.event,control_command="switch-off")
  with self.assertRaisesRegex(ConnectorRejected,"unsupported"):self.gateway.ingest(x,authenticated_tenant_ref="t1")
if __name__=="__main__":unittest.main()
