"""Read-only thermal context structuring; not a battery safety system."""
from datetime import datetime

def _utc_aware(value):
    try: dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    except (ValueError,AttributeError): raise ValueError("observed_at must be ISO-8601")
    if dt.tzinfo is None: raise ValueError("observed_at timezone required")
    return dt

def _to_celsius(value, unit):
    if unit=="C": return float(value)
    if unit=="F": return (float(value)-32)*5/9
    if unit=="K": return float(value)-273.15
    raise ValueError("unsupported temperature unit")

def assess(payload):
    allowed={"asset_ref","chemistry","application","observations","caller_policy"}
    required={"asset_ref","chemistry","application","observations"}
    if not isinstance(payload,dict) or set(payload)-allowed or not required.issubset(payload):
        raise ValueError("invalid input fields")
    if any(not payload[k] for k in ("asset_ref","chemistry","application")):
        raise ValueError("asset and context fields required")
    if not isinstance(payload["observations"],list) or not payload["observations"]:
        raise ValueError("at least one observation required")
    policy=payload.get("caller_policy")
    policy_valid=False
    if policy is not None:
        if set(policy)-{"policy_ref","applicable_chemistry","applicable_application","sensor_locations","review_threshold_c"} or not {"policy_ref","applicable_chemistry","applicable_application","sensor_locations","review_threshold_c"}.issubset(policy):
            raise ValueError("invalid caller policy")
        if not policy["policy_ref"] or not isinstance(policy["review_threshold_c"],(int,float)) or isinstance(policy["review_threshold_c"],bool):
            raise ValueError("invalid policy threshold or reference")
        policy_valid=(policy["applicable_chemistry"]==payload["chemistry"] and policy["applicable_application"]==payload["application"])
    out=[]; events=[]; flags=[]
    for i,o in enumerate(payload["observations"]):
        if not isinstance(o,dict) or set(o)-{"temperature","unit","observed_at","source_ref","sensor_ref","location","operating_state"} or not {"temperature","unit","observed_at","source_ref","sensor_ref"}.issubset(o):
            raise ValueError("invalid observation fields")
        if not isinstance(o["temperature"],(int,float)) or isinstance(o["temperature"],bool) or not o["source_ref"] or not o["sensor_ref"]:
            raise ValueError("invalid temperature or provenance")
        dt=_utc_aware(o["observed_at"])
        c=_to_celsius(o["temperature"],o["unit"])
        row={"record_index":i,"temperature_original":o["temperature"],"unit_original":o["unit"],"temperature_celsius":c,"observed_at":dt.isoformat(),"source_ref":o["source_ref"],"sensor_ref":o["sensor_ref"],"location":o.get("location"),"operating_state":o.get("operating_state")}
        out.append(row)
        if policy is not None:
            if not policy_valid: flags.append("caller_policy_context_mismatch")
            elif o.get("location") not in policy["sensor_locations"]: flags.append("sensor_location_not_covered_by_policy:"+str(o["sensor_ref"]))
            elif c >= policy["review_threshold_c"]:
                events.append({"record_index":i,"event":"caller_policy_review_threshold_reached","policy_ref":policy["policy_ref"],"observed_celsius":c})
    if policy is None: flags.append("no_applicable_caller_policy_supplied")
    if any(out[i]["observed_at"]==out[j]["observed_at"] and out[i]["sensor_ref"]==out[j]["sensor_ref"] and out[i]["temperature_celsius"]!=out[j]["temperature_celsius"] for i in range(len(out)) for j in range(i+1,len(out))):
        flags.append("conflicting_same_sensor_same_timestamp_observations")
    if events: flags.append("caller_policy_threshold_events_require_qualified_review")
    status="review_required" if flags or events else "structured"
    return {"status":status,"asset_ref":payload["asset_ref"],"observations":out,"events":events,"flags":list(dict.fromkeys(flags)),"human_review_required":True,"verification_state":"not_verified","safety_decision":"not_provided"}
