"""Vehicle Service Evidence Structuring: deterministic, read-only reference implementation."""
import datetime, hashlib, json, math
from common import _obj, _txt, _timestamp

def run(payload):
    def run(p):
        p=_obj(p,{"request_id","asset_ref","records"})
        rid=_txt(p["request_id"],"request_id"); asset=_txt(p["asset_ref"],"asset_ref")
        records=p["records"]
        if not isinstance(records,list) or len(records)>500: raise ValueError("records_invalid")
        out=[]
        for x in records:
            x=_obj(x,{"record_ref","service_date","provider_ref","work_summary","parts_refs","evidence_refs","source_ref"})
            date=_txt(x["service_date"],"service_date")
            try: datetime.date.fromisoformat(date)
            except Exception: raise ValueError("service_date_invalid") from None
            for key in ("parts_refs","evidence_refs"):
                if not isinstance(x[key],list) or len(x[key])>100 or any(not isinstance(v,str) or not v.strip() for v in x[key]): raise ValueError(key+"_invalid")
            out.append({"record_ref":_txt(x["record_ref"],"record_ref"),"service_date":date,"provider_ref":_txt(x["provider_ref"],"provider_ref"),"work_summary":_txt(x["work_summary"],"work_summary",2000),"parts_refs":x["parts_refs"],"evidence_refs":x["evidence_refs"],"source_ref":_txt(x["source_ref"],"source_ref")})
        out.sort(key=lambda z:(z["service_date"],z["record_ref"]))
        return {"request_id":rid,"skill_id":"axis.road.vehicle-service-evidence-structuring","skill_version":"0.1.0","asset_ref":asset,"records":out,"record_count":len(out),"work_quality_verified":False,"human_review_required":True,"limitations":["Records are structured, not authenticated; provider and evidence references are caller-supplied.","No assessment of repair quality, warranty entitlement, compliance, roadworthiness or return-to-service."]}
