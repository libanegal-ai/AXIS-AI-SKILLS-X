import hashlib,sys,unittest,uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from envelope import build_envelope,validate_envelope,EnvelopeError
def metadata():
 return dict(message_id=str(uuid.uuid4()),message_type="asset.observation.created",schema_id="axis.asset.observation",schema_version="1.0.0",profile_id="axis.readonly.telemetry",profile_version="1.0.0",producer_id="operator.gateway",consumer_scope="tenant:read",tenant_id=str(uuid.uuid4()),domain="road_automotive",asset_class="vehicle",asset_ref="asset:123",source_ref="oem:456",event_time="2026-12-24T10:00:00Z",created_at="2026-12-24T10:00:01Z",correlation_id=str(uuid.uuid4()),content_type="application/json",classification="internal",purpose_ref="agreement:read-only")
class EnvelopeTests(unittest.TestCase):
 def test_build_valid_envelope(self):
  x=build_envelope(payload={"temperature_c":21.5,"quality":"measured"},**metadata())
  self.assertEqual(x.domain,"road_automotive");self.assertEqual(len(x.payload_sha256),64)
 def test_digest_tampering_rejected(self):
  x=build_envelope(payload={"state":"ok"},**metadata());value={**x.__dict__,"payload":{"state":"tampered"}}
  with self.assertRaises(EnvelopeError):validate_envelope(value)
 def test_missing_required_field_rejected(self):
  m=metadata();m.pop("tenant_id")
  with self.assertRaises(EnvelopeError):build_envelope(payload={},**m)
 def test_unknown_top_level_field_rejected(self):
  m=metadata();m["unexpected"]="value"
  with self.assertRaises(EnvelopeError):build_envelope(payload={},**m)
 def test_timezone_required(self):
  m=metadata();m["event_time"]="2026-12-24T10:00:00"
  with self.assertRaises(EnvelopeError):build_envelope(payload={},**m)
 def test_unknown_domain_rejected(self):
  m=metadata();m["domain"]="unknown"
  with self.assertRaises(EnvelopeError):build_envelope(payload={},**m)
 def test_payload_nan_rejected(self):
  with self.assertRaises(EnvelopeError):build_envelope(payload={"x":float("nan")},**metadata())
 def test_payload_limit(self):
  with self.assertRaises(EnvelopeError):build_envelope(payload={"blob":"x"*1_050_000},**metadata())
 def test_semver_required(self):
  m=metadata();m["schema_version"]="latest"
  with self.assertRaises(EnvelopeError):build_envelope(payload={},**m)
if __name__=="__main__":unittest.main()
