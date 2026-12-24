"""Vehicle Identity & Configuration Linking: deterministic, read-only reference implementation."""
import datetime, hashlib, json, math
from common import _obj, _txt, _timestamp

def run(payload):
    def run(p):
        p=_obj(p,{"request_id","identifiers","records"})
        rid=_txt(p["request_id"],"request_id")
        ids=p["identifiers"]; recs=p["records"]
        if not isinstance(ids,list) or not ids or len(ids)>50: raise ValueError("identifiers_invalid")
        if not isinstance(recs,list) or len(recs)>500: raise ValueError("records_invalid")
        wanted=set()
        for x in ids:
            x=_obj(x,{"type","value","source_ref"})
            wanted.add((_txt(x["type"],"identifier_type"),_txt(x["value"],"identifier_value")))
        matches=[]
        for x in recs:
            x=_obj(x,{"record_ref","identifier_type","identifier_value","configuration_ref","source_ref"})
            if (_txt(x["identifier_type"],"identifier_type"),_txt(x["identifier_value"],"identifier_value")) in wanted:
                matches.append({k:_txt(x[k],k) for k in ("record_ref","identifier_type","identifier_value","configuration_ref","source_ref")})
        configs=sorted({m["configuration_ref"] for m in matches})
        status="unresolved_no_exact_match" if not matches else ("conflict_human_review" if len(configs)>1 else "candidate_link_human_review")
        return {"request_id":rid,"skill_id":"axis.road.vehicle-identity-configuration-linking","skill_version":"0.1.0","status":status,"matched_records":matches,"candidate_configuration_refs":configs,"identity_verified":False,"human_review_required":True,"limitations":["Exact caller-supplied reference matching only; no VIN decoding or identity authentication.","Source ownership, record authenticity and configuration correctness are not verified."]}
