"""Authenticated, replay-resistant Battery telemetry ingestion contract."""
from __future__ import annotations
import json,math
from datetime import datetime,timezone
class TelemetryError(ValueError): pass
class BatteryTelemetryIngress:
 def __init__(self,*,verify_signature,authorise_source,authorise_asset,claim_event,append_event,audit_append,max_clock_skew_seconds=300):
  for n,v in locals().copy().items():
   if n in {"verify_signature","authorise_source","authorise_asset","claim_event","append_event","audit_append"} and not callable(v): raise TypeError(n+" callback required")
  if type(max_clock_skew_seconds)!=int or max_clock_skew_seconds<0: raise ValueError("invalid clock skew")
  self.verify=verify_signature; self.source=authorise_source; self.asset=authorise_asset; self.claim=claim_event; self.append=append_event; self.audit=audit_append; self.skew=max_clock_skew_seconds
 def ingest(self,*,tenant_id,actor_id,source_id,key_id,signature,raw_body,received_at=None):
  if not all(isinstance(x,str) and x.strip() for x in (tenant_id,actor_id,source_id,key_id,signature)): raise TelemetryError("authenticated source context required")
  if not isinstance(raw_body,bytes) or not raw_body or len(raw_body)>262144: raise TelemetryError("invalid telemetry body size")
  if not self.verify(source_id,key_id,signature,raw_body): raise PermissionError("source signature rejected")
  if not self.source(tenant_id,source_id): raise PermissionError("source is not authorised for tenant")
  try: event=json.loads(raw_body.decode("utf-8"))
  except Exception: raise TelemetryError("invalid JSON telemetry envelope") from None
  if not isinstance(event,dict): raise TelemetryError("event object required")
  required=("event_id","asset_ref","observed_at","measurements")
  if any(k not in event for k in required): raise TelemetryError("required event fields missing")
  if not all(isinstance(event[k],str) and event[k].strip() for k in required[:3]): raise TelemetryError("invalid event identity fields")
  if not self.asset(tenant_id,event["asset_ref"]): raise PermissionError("asset not available in tenant")
  try:
   ts=datetime.fromisoformat(event["observed_at"].replace("Z","+00:00"))
   if ts.tzinfo is None: raise ValueError()
   ts=ts.astimezone(timezone.utc)
  except Exception: raise TelemetryError("observed_at must be timezone-aware ISO-8601") from None
  now=received_at or datetime.now(timezone.utc)
  if now.tzinfo is None: raise TelemetryError("received_at must be timezone-aware")
  if (ts-now).total_seconds()>self.skew: raise TelemetryError("event timestamp exceeds permitted future skew")
  ms=event["measurements"]
  if not isinstance(ms,list) or not ms: raise TelemetryError("measurements array required")
  for m in ms:
   if not isinstance(m,dict) or not isinstance(m.get("name"),str) or not isinstance(m.get("unit"),str) or not m["unit"].strip(): raise TelemetryError("each measurement needs name and explicit unit")
   v=m.get("value")
   if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): raise TelemetryError("measurement value must be finite numeric")
  if not self.claim(tenant_id,source_id,event["event_id"]):
   return {"status":"duplicate_ignored","event_id":event["event_id"]}
  record={"tenant_id":tenant_id,"actor_id":actor_id,"source_id":source_id,"event_id":event["event_id"],"asset_ref":event["asset_ref"],"observed_at":ts.isoformat(),"received_at":now.astimezone(timezone.utc).isoformat(),"measurements":ms,"source_verification":"signature_validated_by_host","measurement_verification":"not_verified","raw_envelope":event}
  self.append(record)
  self.audit({"event_type":"battery.telemetry.ingested","tenant_id":tenant_id,"actor_id":actor_id,"source_id":source_id,"asset_ref":event["asset_ref"],"event_id":event["event_id"]})
  return {"status":"accepted","event_id":event["event_id"],"asset_ref":event["asset_ref"],"measurement_verification":"not_verified"}
