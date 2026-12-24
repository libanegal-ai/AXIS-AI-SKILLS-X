"""AXIS transport-independent message envelope v0.1.

This validates a canonical metadata envelope and a bounded JSON payload. It does
not implement any vendor protocol, transport, external interoperability or
safety-critical command channel.
"""
from __future__ import annotations
import hashlib,json,re,uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any,Mapping

DOMAINS=frozenset({"road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"})
CLASSIFICATIONS=frozenset({"public","internal","confidential","restricted"})
CONTENT_TYPES=frozenset({"application/json"})
_SEMVER=re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
_TOKEN=re.compile(r"^[a-z][a-z0-9._:-]{1,127}$")
_HEX=re.compile(r"^[0-9a-f]{64}$")
class EnvelopeError(ValueError):pass

def _uuid(value,name):
 try:return str(uuid.UUID(value))
 except (ValueError,TypeError,AttributeError):raise EnvelopeError(name+" must be a UUID") from None

def _timestamp(value,name):
 if not isinstance(value,str) or len(value)>40:raise EnvelopeError(name+" must be a bounded ISO-8601 timestamp")
 try:parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
 except ValueError:raise EnvelopeError(name+" is invalid") from None
 if parsed.tzinfo is None or parsed.utcoffset() is None:raise EnvelopeError(name+" must include a timezone")
 return parsed

def canonical_json(value):
 try:
  encoded=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 except (TypeError,ValueError):
  raise EnvelopeError("payload must be finite JSON-compatible data") from None
 if len(encoded.encode("utf-8"))>1_048_576:raise EnvelopeError("payload exceeds 1 MiB")
 return encoded

@dataclass(frozen=True)
class MobilityEnvelope:
 message_id:str
 message_type:str
 schema_id:str
 schema_version:str
 profile_id:str
 profile_version:str
 producer_id:str
 consumer_scope:str
 tenant_id:str
 domain:str
 asset_class:str
 asset_ref:str|None
 source_ref:str
 event_time:str
 created_at:str
 correlation_id:str
 causation_id:str|None
 sequence_ref:str|None
 content_type:str
 classification:str
 purpose_ref:str
 payload:Mapping[str,Any]
 payload_sha256:str

def validate_envelope(value:Mapping[str,Any])->MobilityEnvelope:
 if not isinstance(value,Mapping):raise EnvelopeError("envelope must be an object")
 required={"message_id","message_type","schema_id","schema_version","profile_id","profile_version","producer_id","consumer_scope","tenant_id","domain","asset_class","source_ref","event_time","created_at","correlation_id","content_type","classification","purpose_ref","payload","payload_sha256"}
 optional={"asset_ref","causation_id","sequence_ref"}
 if set(value)-required-optional or required-set(value):raise EnvelopeError("envelope has missing or unknown top-level fields")
 message_id=_uuid(value["message_id"],"message_id");tenant=_uuid(value["tenant_id"],"tenant_id");corr=_uuid(value["correlation_id"],"correlation_id")
 causation=value.get("causation_id")
 if causation is not None:causation=_uuid(causation,"causation_id")
 for name in ("message_type","schema_id","profile_id","producer_id","asset_class","source_ref","purpose_ref"):
  item=value[name]
  if not isinstance(item,str) or not _TOKEN.fullmatch(item):raise EnvelopeError(name+" has invalid syntax")
 for name in ("schema_version","profile_version"):
  if not isinstance(value[name],str) or not _SEMVER.fullmatch(value[name]):raise EnvelopeError(name+" must be semantic version")
 if value["domain"] not in DOMAINS:raise EnvelopeError("unsupported mobility domain")
 if value["classification"] not in CLASSIFICATIONS:raise EnvelopeError("unsupported data classification")
 if value["content_type"] not in CONTENT_TYPES:raise EnvelopeError("unsupported content type")
 scope=value["consumer_scope"]
 if not isinstance(scope,str) or not scope or len(scope)>256:raise EnvelopeError("consumer_scope must be a bounded non-empty scope")
 if value.get("asset_ref") is not None and (not isinstance(value["asset_ref"],str) or len(value["asset_ref"])>256 or not value["asset_ref"]):raise EnvelopeError("asset_ref invalid")
 seq=value.get("sequence_ref")
 if seq is not None and (not isinstance(seq,str) or not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}",seq)):raise EnvelopeError("sequence_ref invalid")
 _timestamp(value["event_time"],"event_time");_timestamp(value["created_at"],"created_at")
 payload=value["payload"]
 if not isinstance(payload,Mapping):raise EnvelopeError("payload must be an object")
 encoded=canonical_json(payload);digest=hashlib.sha256(encoded.encode("utf-8")).hexdigest()
 if not isinstance(value["payload_sha256"],str) or not _HEX.fullmatch(value["payload_sha256"]) or digest!=value["payload_sha256"]:
  raise EnvelopeError("payload digest mismatch")
 return MobilityEnvelope(message_id,value["message_type"],value["schema_id"],value["schema_version"],value["profile_id"],value["profile_version"],value["producer_id"],scope,tenant,value["domain"],value["asset_class"],value.get("asset_ref"),value["source_ref"],value["event_time"],value["created_at"],corr,causation,seq,value["content_type"],value["classification"],value["purpose_ref"],dict(payload),digest)

def build_envelope(*,payload:Mapping[str,Any],**metadata)->MobilityEnvelope:
 encoded=canonical_json(payload)
 value={**metadata,"payload":payload,"payload_sha256":hashlib.sha256(encoded.encode("utf-8")).hexdigest()}
 return validate_envelope(value)
