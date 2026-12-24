"""Vehicle Service Evidence Structuring — deterministic read-only AXIS reference Skill."""
import datetime, json, math
def obj(v,keys):
    if not isinstance(v,dict) or set(v)!=set(keys): raise ValueError("object_fields_mismatch")
    return v
def txt(v,maximum=2000):
    if not isinstance(v,str) or not v.strip() or len(v)>maximum: raise ValueError("text_invalid")
    return v.strip()
def run(p):
    p=obj(p,{"request_id","asset_ref","records"}); rid=txt(p["request_id"]); asset=txt(p["asset_ref"])
    if not isinstance(p["records"],list) or len(p["records"])>500: raise ValueError("records_invalid")
    out=[]
    for x in p["records"]:
        x=obj(x,{"record_ref","service_date","provider_ref","work_summary","evidence_refs","source_ref"})
        date=txt(x["service_date"])
        try: datetime.date.fromisoformat(date)
        except ValueError: raise ValueError("service_date_invalid") from None
        if not isinstance(x["evidence_refs"],list) or any(not isinstance(v,str) or not v.strip() for v in x["evidence_refs"]): raise ValueError("evidence_refs_invalid")
        out.append({"record_ref":txt(x["record_ref"]),"service_date":date,"provider_ref":txt(x["provider_ref"]),"work_summary":txt(x["work_summary"],2000),"evidence_refs":x["evidence_refs"],"source_ref":txt(x["source_ref"])})
    out.sort(key=lambda r:(r["service_date"],r["record_ref"]))
    return {"request_id":rid,"skill_id":"axis.road.vehicle-service-evidence-structuring","skill_version":"0.1.0","asset_ref":asset,"records":out,"record_count":len(out),"work_quality_verified":False,"human_review_required":True,"limitations":["Caller-supplied records and evidence are not authenticated.","No assessment of work quality, safety, warranty, compliance or return-to-service."]}
