"""Read-only road vehicle data intake, normalisation and quality assessment."""
from __future__ import annotations
import hashlib, json, re, uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping
from authorization import AuthorizationRequest, authorize

ENGINE_VERSION = "0.1.0"
SOURCE_TYPES = {"oem_export", "bms_export", "workshop_record", "fleet_export", "user_supplied"}
PURPOSES = {"vehicle_intelligence", "maintenance_evidence", "fleet_reporting"}
CONVERSIONS = {
 ("odometer","km"):("km",Decimal("1")), ("odometer","mi"):("km",Decimal("1.609344")),
 ("speed","km/h"):("km/h",Decimal("1")), ("speed","mph"):("km/h",Decimal("1.609344")),
 ("voltage","V"):("V",Decimal("1")), ("voltage","mV"):("V",Decimal("0.001")),
 ("current","A"):("A",Decimal("1")), ("current","mA"):("A",Decimal("0.001")),
 ("temperature","°C"):("°C",Decimal("1")), ("temperature","°F"):("°C",Decimal(5)/Decimal(9)),
 ("energy","kWh"):("kWh",Decimal("1")), ("energy","Wh"):("kWh",Decimal("0.001")),
 ("fuel_volume","L"):("L",Decimal("1")), ("fuel_volume","mL"):("L",Decimal("0.001")),
 ("state_of_charge","%"):("%",Decimal("1")), ("state_of_charge","fraction"):("%",Decimal("100")),
}
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")

class VehicleDataError(ValueError):
    """Invalid intake, provenance or permission metadata."""

def _text(value: Any, field: str, limit: int = 256) -> str:
    if not isinstance(value,str) or not value.strip() or len(value)>limit:
        raise VehicleDataError(f"{field} must be non-empty text (max {limit})")
    return value.strip()

def _timestamp(value: Any, field: str):
    raw=_text(value,field,64)
    try: parsed=datetime.fromisoformat(raw.replace("Z","+00:00"))
    except ValueError: raise VehicleDataError(f"{field} must be ISO-8601") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None: raise VehicleDataError(f"{field} must include a timezone")
    return raw,parsed.astimezone(timezone.utc)

def _number(value: Any, field: str) -> Decimal:
    if isinstance(value,bool) or not isinstance(value,(str,int,float,Decimal)): raise VehicleDataError(f"{field} must be numeric")
    try: number=Decimal(str(value))
    except (InvalidOperation,ValueError): raise VehicleDataError(f"{field} must be numeric") from None
    if not number.is_finite(): raise VehicleDataError(f"{field} must be finite")
    return number

def _digest(value: Mapping[str,Any]) -> str:
    try: raw=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
    except (TypeError,ValueError): raise VehicleDataError("payload must contain finite JSON-compatible values") from None
    if len(raw)>2_000_000: raise VehicleDataError("payload exceeds 2 MB")
    return hashlib.sha256(raw).hexdigest()

def _tenant(principal: Any) -> str:
    try: return str(uuid.UUID(principal.tenant_id))
    except (AttributeError,TypeError,ValueError): raise VehicleDataError("authenticated principal requires UUID tenant_id") from None

class RoadVehicleDataPipeline:
    """Authorised deterministic intake pipeline; no storage or network access."""
    def process(self, *, principal: Any, now: int, payload: Mapping[str,Any]) -> dict[str,Any]:
        tenant=_tenant(principal)
        authorize(principal,AuthorizationRequest(action="road.data.ingest",resource_tenant_id=tenant,required_permission="road.data.ingest",data_classification="internal",environment=principal.context.environment),now=now)
        if not isinstance(payload,Mapping): raise VehicleDataError("payload must be an object")
        required={"request_id","asset_ref","source","permission","purpose","observations"}
        if set(payload)!=required: raise VehicleDataError(f"payload must contain exactly {sorted(required)}")
        request_id=_text(payload["request_id"],"request_id",128); asset=_text(payload["asset_ref"],"asset_ref",128)
        if not _ID.fullmatch(asset): raise VehicleDataError("asset_ref has invalid format")
        purpose=payload["purpose"]
        if purpose not in PURPOSES: raise VehicleDataError("unsupported processing purpose")
        source=payload["source"]
        if not isinstance(source,Mapping) or set(source)-{"source_type","source_reference","captured_at","source_version"}: raise VehicleDataError("source has invalid shape")
        source_type=source.get("source_type")
        if source_type not in SOURCE_TYPES: raise VehicleDataError("unsupported source_type")
        source_ref=_text(source.get("source_reference"),"source.source_reference",512)
        captured_raw,captured=_timestamp(source.get("captured_at"),"source.captured_at")
        if source.get("source_version") is not None: _text(source["source_version"],"source.source_version",128)
        perm=payload["permission"]
        if not isinstance(perm,Mapping) or set(perm)!={"status","reference","permitted_purposes","permitted_fields"}: raise VehicleDataError("permission record has invalid shape")
        if perm["status"]!="granted": raise VehicleDataError("data permission is not marked granted")
        perm_ref=_text(perm["reference"],"permission.reference",512)
        purposes=perm["permitted_purposes"]; fields=perm["permitted_fields"]
        if not isinstance(purposes,list) or purpose not in purposes: raise VehicleDataError("permission does not include requested purpose")
        if not isinstance(fields,list) or not fields or any(not isinstance(x,str) or not x.strip() for x in fields): raise VehicleDataError("permitted_fields must enumerate non-empty fields")
        observations=payload["observations"]
        if not isinstance(observations,list) or not 1<=len(observations)<=5000: raise VehicleDataError("observations must contain 1..5000 entries")
        output=[]; findings=[]; seen=set(); duplicates=unsupported=normalised=0
        for i,item in enumerate(observations):
            if not isinstance(item,Mapping) or set(item)-{"field","value","unit","observed_at","record_reference"} or not {"field","value","unit","observed_at"}.issubset(item): raise VehicleDataError(f"observations[{i}] has invalid shape")
            field=_text(item["field"],f"observations[{i}].field",80)
            if field not in fields: raise VehicleDataError(f"field {field!r} is outside declared permission scope")
            value=_number(item["value"],f"observations[{i}].value"); unit=_text(item["unit"],f"observations[{i}].unit",32)
            raw_time,observed=_timestamp(item["observed_at"],f"observations[{i}].observed_at")
            record_ref=item.get("record_reference")
            if record_ref is not None: record_ref=_text(record_ref,f"observations[{i}].record_reference",256)
            key=(field,str(value),unit,raw_time); duplicate=key in seen
            if duplicate: duplicates+=1; findings.append({"code":"DUPLICATE_OBSERVATION","severity":"warning","index":i})
            seen.add(key); conversion=CONVERSIONS.get((field,unit))
            if conversion:
                canonical_unit,factor=conversion; canonical_value=format(value*factor,"f"); status="normalised"; normalised+=1
            else:
                canonical_unit=canonical_value=None; status="unsupported_unit"; unsupported+=1
                findings.append({"code":"UNSUPPORTED_FIELD_UNIT","severity":"warning","index":i})
            if observed>datetime.now(timezone.utc): findings.append({"code":"OBSERVATION_TIMESTAMP_IN_FUTURE","severity":"warning","index":i})
            output.append({"index":i,"field":field,"source_value":str(value),"source_unit":unit,"canonical_value":canonical_value,"canonical_unit":canonical_unit,"observed_at_source":raw_time,"observed_at_utc":observed.isoformat().replace("+00:00","Z"),"record_reference":record_ref,"status":status,"duplicate_in_request":duplicate})
        return {"request_id":request_id,"engine_version":ENGINE_VERSION,"tenant_id":tenant,"asset_ref":asset,"purpose":purpose,
          "source":{"type":source_type,"reference":source_ref,"captured_at":captured_raw,"captured_at_utc":captured.isoformat().replace("+00:00","Z")},
          "permission":{"status":"caller_declared_granted","reference":perm_ref,"verification":"NOT_INDEPENDENTLY_VERIFIED"},
          "payload_sha256":_digest(payload),"status":"processed_with_findings" if findings else "processed","observations":output,
          "quality":{"received":len(output),"normalised":normalised,"unsupported":unsupported,"duplicates":duplicates,"findings":findings},
          "limitations":["Source authenticity, legal authority and underlying permission are not independently verified.","No measurement truth, sensor calibration, completeness or roadworthiness is established.","No battery/vehicle safety, condition or regulatory assessment is performed.","No storage, network integration, proprietary protocol parsing or vehicle actuation is performed."]}
