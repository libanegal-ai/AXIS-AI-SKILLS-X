"""Fleet Maintenance Pattern Summary — deterministic read-only AXIS reference Skill."""
import datetime, json, math
def obj(v,keys):
    if not isinstance(v,dict) or set(v)!=set(keys): raise ValueError("object_fields_mismatch")
    return v
def txt(v,maximum=2000):
    if not isinstance(v,str) or not v.strip() or len(v)>maximum: raise ValueError("text_invalid")
    return v.strip()
def run(p):
    p=obj(p,{"request_id","records"}); rid=txt(p["request_id"])
    if not isinstance(p["records"],list) or len(p["records"])>10000: raise ValueError("records_invalid")
    groups={}
    for x in p["records"]:
        x=obj(x,{"asset_ref","record_ref","category","status","event_date","source_ref"})
        date=txt(x["event_date"])
        try: datetime.date.fromisoformat(date)
        except ValueError: raise ValueError("event_date_invalid") from None
        status=txt(x["status"])
        if status not in {"open","in_progress","completed","cancelled","unknown"}: raise ValueError("status_invalid")
        asset=txt(x["asset_ref"]); g=groups.setdefault(asset,{"count":0,"statuses":{},"categories":set(),"sources":set()})
        g["count"]+=1; g["statuses"][status]=g["statuses"].get(status,0)+1; g["categories"].add(txt(x["category"])); g["sources"].add(txt(x["source_ref"]))
    summary=[{"asset_ref":a,"record_count":g["count"],"status_counts":dict(sorted(g["statuses"].items())),"categories":sorted(g["categories"]),"source_refs":sorted(g["sources"])} for a,g in sorted(groups.items())]
    return {"request_id":rid,"skill_id":"axis.road.fleet-maintenance-pattern-summary","skill_version":"0.1.0","asset_summaries":summary,"total_records":len(p["records"]),"predictive_failure_probability":None,"remaining_useful_life":None,"human_review_required":True,"limitations":["Descriptive aggregation of supplied records only.","No failure prediction, diagnosis, safety or roadworthiness conclusion."]}
