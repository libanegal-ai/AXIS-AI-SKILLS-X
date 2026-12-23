"""Transparent charging-session arithmetic; not a charger or battery safety controller."""
from datetime import datetime

def _dt(value):
    try: result=datetime.fromisoformat(value.replace("Z","+00:00"))
    except (ValueError,AttributeError): raise ValueError("timestamp must be ISO-8601")
    if result.tzinfo is None: raise ValueError("timestamp timezone required")
    return result

def analyse(payload):
    if not isinstance(payload,dict) or set(payload)!={"asset_ref","sessions"}:
        raise ValueError("expected asset_ref and sessions only")
    if not isinstance(payload["asset_ref"],str) or not payload["asset_ref"]:
        raise ValueError("asset_ref required")
    if not isinstance(payload["sessions"],list) or not payload["sessions"]:
        raise ValueError("at least one session required")
    metrics=[]; flags=[]
    allowed={"session_ref","started_at","ended_at","energy_delivered_kwh","energy_input_kwh","measurement_boundary","input_boundary","output_boundary","cost_amount_minor","currency","source_ref","notes"}
    required={"session_ref","started_at","ended_at","energy_delivered_kwh","measurement_boundary"}
    for i,s in enumerate(payload["sessions"]):
        if not isinstance(s,dict) or set(s)-allowed or not required.issubset(s):
            raise ValueError("invalid session fields")
        if not s["session_ref"] or not s["measurement_boundary"]:
            raise ValueError("session reference and measurement boundary required")
        start,end=_dt(s["started_at"]),_dt(s["ended_at"])
        if end<=start: raise ValueError("session end must be after start")
        delivered=s["energy_delivered_kwh"]
        if isinstance(delivered,bool) or not isinstance(delivered,(int,float)) or delivered<0:
            raise ValueError("delivered energy must be non-negative")
        hours=(end-start).total_seconds()/3600
        row={"session_ref":s["session_ref"],"duration_hours":hours,"energy_delivered_kwh":float(delivered),"average_delivered_power_kw":float(delivered)/hours if hours else None,"measurement_boundary":s["measurement_boundary"]}
        if "energy_input_kwh" in s:
            incoming=s["energy_input_kwh"]
            if isinstance(incoming,bool) or not isinstance(incoming,(int,float)) or incoming<0: raise ValueError("input energy must be non-negative")
            row["energy_input_kwh"]=float(incoming)
            if s.get("input_boundary") and s.get("output_boundary") and s["input_boundary"]==s["output_boundary"]:
                row["input_to_delivered_ratio"]=float(delivered)/float(incoming) if incoming>0 else None
            else: flags.append("energy_measurement_boundaries_not_declared_comparable:"+s["session_ref"])
        if "cost_amount_minor" in s or "currency" in s:
            if not isinstance(s.get("cost_amount_minor"),int) or isinstance(s.get("cost_amount_minor"),bool) or s["cost_amount_minor"]<0 or not isinstance(s.get("currency"),str) or len(s["currency"])!=3 or not s["currency"].isalpha() or not s["currency"].isupper():
                raise ValueError("cost requires non-negative integer minor units and ISO-style currency code")
            row["cost_amount_minor"]=s["cost_amount_minor"]; row["currency"]=s["currency"]
            row["cost_per_delivered_kwh_minor"]=s["cost_amount_minor"]/delivered if delivered>0 else None
        if "source_ref" not in s or not s["source_ref"]: flags.append("source_provenance_missing:"+s["session_ref"])
        metrics.append(row)
    return {"status":"review_required" if flags else "calculated","asset_ref":payload["asset_ref"],"session_metrics":metrics,"flags":list(dict.fromkeys(flags)),"human_review_required":True,"verification_state":"not_verified"}
