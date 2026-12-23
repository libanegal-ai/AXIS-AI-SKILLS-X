import sys,unittest,json
from pathlib import Path
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from telemetry_ingress import BatteryTelemetryIngress,TelemetryError
class Tests(unittest.TestCase):
 def setUp(self):
  self.saved=[]; self.ids=set()
  self.ing=BatteryTelemetryIngress(verify_signature=lambda *a:True,authorise_source=lambda *a:True,authorise_asset=lambda *a:True,persist_event=self.persist_once)
  self.event={"event_id":"e1","asset_ref":"a1","observed_at":"2026-12-23T05:00:00Z","measurements":[{"name":"voltage","value":400.2,"unit":"V"}]}
 def persist_once(self,record):\n  key=(record["tenant_id"],record["source_id"],record["event_id"])\n  if key in self.ids: return False\n  self.ids.add(key); self.saved.append(record); return True\n def ingest(self,**kw):
  a=dict(tenant_id="t",actor_id="a",source_id="s",key_id="k",signature="sig",raw_body=json.dumps(self.event).encode(),received_at=datetime(2026,12,23,5,1,tzinfo=timezone.utc)); a.update(kw); return self.ing.ingest(**a)
 def test_valid_event_preserves_units_and_is_unverified(self):
  r=self.ingest(); self.assertEqual(r["status"],"accepted"); self.assertEqual(self.saved[0]["measurements"][0]["unit"],"V"); self.assertEqual(r["measurement_verification"],"not_verified")
 def test_duplicate_event_ignored(self):
  self.ingest(); self.assertEqual(self.ingest()["status"],"duplicate_ignored"); self.assertEqual(len(self.saved),1)
 def test_signature_rejected(self):
  self.ing.verify=lambda *a:False
  with self.assertRaises(PermissionError): self.ingest()
 def test_source_or_asset_authorisation_required(self):
  self.ing.source=lambda *a:False
  with self.assertRaises(PermissionError): self.ingest()
  self.ing.source=lambda *a:True; self.ing.asset=lambda *a:False
  with self.assertRaises(PermissionError): self.ingest()
 def test_timezone_and_explicit_units_required(self):
  self.event["observed_at"]="2026-12-23T05:00:00"
  with self.assertRaises(TelemetryError): self.ingest()
  self.event["observed_at"]="2026-12-23T05:00:00Z"; self.event["measurements"][0].pop("unit")
  with self.assertRaises(TelemetryError): self.ingest()
 def test_future_and_nonfinite_values_rejected(self):
  self.event["observed_at"]="2026-12-23T06:00:00Z"
  with self.assertRaises(TelemetryError): self.ingest()
  self.event["observed_at"]="2026-12-23T05:00:00Z"; self.event["measurements"][0]["value"]=float("nan")
  with self.assertRaises(TelemetryError): self.ingest()
if __name__=="__main__": unittest.main()
