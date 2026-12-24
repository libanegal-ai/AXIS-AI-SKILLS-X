"""AXIS work-zone and road-closure record validation; no live control or routing."""
from datetime import datetime
from hashlib import sha256
import json

STATUSES={"planned","active","completed","cancelled","unknown"}
WORK_TYPES={"maintenance","construction","utility_work","event","emergency_report","other"}
def assess_work_zone(record, *, tenant_ref, purpose="work_zone_record_review"):
    if not isinstance(tenant_ref,str) or not tenant_ref.strip():
        raise ValueError("tenant_ref is required")
    if purpose!="work_zone_record_review":
        raise ValueError("unsupported purpose")
    if not isinstance(record,dict):
        raise ValueError("record must be an object")
    required={"work_zone_ref","jurisdiction_ref","source_ref","work_type","status","start_time","end_time"}
    if required-record.keys():
        raise ValueError("missing required fields")
    for key in ("work_zone_ref","jurisdiction_ref","source_ref"):
        if not isinstance(record[key],str) or not record[key].strip():
            raise ValueError(f"{key} must be non-empty")
    if record["work_type"] not in WORK_TYPES: raise ValueError("invalid work_type")
    if record["status"] not in STATUSES: raise ValueError("invalid status")
    try:
        start=datetime.fromisoformat(record["start_time"].replace("Z","+00:00"))
        end=datetime.fromisoformat(record["end_time"].replace("Z","+00:00"))
        if start.tzinfo is None or end.tzinfo is None or end<=start: raise ValueError()
    except (ValueError,AttributeError,TypeError):
        raise ValueError("timestamps must be timezone-aware and end after start")
    forbidden={"person_id","worker_id","driver_id","vehicle_id","registration_number","face_embedding","device_id"}
    if forbidden.intersection(record):
        raise ValueError("personal or individual tracking fields are not accepted")
    lanes=record.get("lanes_affected")
    if lanes is not None and (not isinstance(lanes,int) or isinstance(lanes,bool) or lanes<0):
        raise ValueError("lanes_affected must be a non-negative integer")
    # A record's status is reported metadata, not a live or independently verified road condition.
    digest=sha256(json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    return {
      "work_zone_ref":record["work_zone_ref"],"jurisdiction_ref":record["jurisdiction_ref"],
      "work_type":record["work_type"],"reported_status":record["status"],
      "start_time":start.isoformat(),"end_time":end.isoformat(),
      "lanes_affected":lanes,"reported_closure":record.get("reported_closure"),
      "live_status_verified":False,"source_ref":record["source_ref"],
      "source_record_sha256":digest,"review_status":"human_review_required",
      "limitations":[
        "caller-supplied record only; status and source are not independently authenticated",
        "not a live road-closure feed, traffic authority notice or legal determination",
        "does not publish alerts, direct road users, calculate routes or control infrastructure",
        "no worker, driver, vehicle, face or device identification",
        "host must enforce jurisdictional authority, tenant isolation, privacy, access and retention"
      ]
    }
