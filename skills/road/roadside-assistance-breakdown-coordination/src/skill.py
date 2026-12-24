"""AXIS roadside assistance request structuring; no dispatch or emergency response."""
from datetime import datetime
from hashlib import sha256
import json

REQUEST_TYPES={"breakdown","flat_tyre","battery_issue","out_of_fuel","lockout","towing_request","other"}
STATUSES={"submitted","under_review","assigned_by_operator","resolved","cancelled","unknown"}
def structure_request(record, *, tenant_ref, purpose="assistance_request_intake"):
    if not isinstance(tenant_ref,str) or not tenant_ref.strip(): raise ValueError("tenant_ref is required")
    if purpose!="assistance_request_intake": raise ValueError("unsupported purpose")
    if not isinstance(record,dict): raise ValueError("record must be an object")
    required={"request_ref","jurisdiction_ref","source_ref","request_type","status","reported_at"}
    if required-record.keys(): raise ValueError("missing required fields")
    for k in ("request_ref","jurisdiction_ref","source_ref"):
        if not isinstance(record[k],str) or not record[k].strip(): raise ValueError(f"{k} must be non-empty")
    if record["request_type"] not in REQUEST_TYPES: raise ValueError("invalid request_type")
    if record["status"] not in STATUSES: raise ValueError("invalid status")
    try:
        dt=datetime.fromisoformat(record["reported_at"].replace("Z","+00:00"))
        if dt.tzinfo is None: raise ValueError()
    except (ValueError,AttributeError,TypeError): raise ValueError("reported_at must be timezone-aware ISO-8601")
    forbidden={"person_name","phone_number","email","driver_id","vehicle_id","registration_number","face_embedding","device_id","precise_location"}
    if forbidden.intersection(record): raise ValueError("personal identifiers and precise location are not accepted in this Skill")
    urgency=record.get("caller_reported_urgency","unspecified")
    if urgency not in {"unspecified","routine","priority","emergency_reported"}: raise ValueError("invalid caller_reported_urgency")
    digest=sha256(json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    return {
      "request_ref":record["request_ref"],"jurisdiction_ref":record["jurisdiction_ref"],
      "request_type":record["request_type"],"reported_status":record["status"],
      "reported_at":dt.isoformat(),"caller_reported_urgency":urgency,
      "urgency_independently_assessed":False,"dispatch_performed":False,
      "source_ref":record["source_ref"],"source_record_sha256":digest,
      "review_status":"human_operator_review_required",
      "limitations":[
        "caller-reported intake only; source, identity and request details are not authenticated",
        "not an emergency service and does not assess medical or life-safety severity",
        "does not dispatch, assign providers, contact responders, share live location or initiate payment",
        "do not include personal identifiers or precise location in this payload",
        "host application must separately implement consent, secure contact/location handling, tenant isolation and retention",
        "emergency callers must use the locally authorised emergency channel; this Skill is not a substitute"
      ]
    }
