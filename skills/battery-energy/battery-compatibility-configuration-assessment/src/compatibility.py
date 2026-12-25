"""Reference comparison of declared battery attributes to caller requirements."""
import math

BATTERY_FIELDS={"chemistry","nominal_voltage_v","operating_voltage_min_v","operating_voltage_max_v","capacity_ah","energy_kwh","connector_id","configuration_ref"}
APP_FIELDS={"application_type","asset_model","required_configuration_ref"}
NUMERIC={"nominal_voltage_v","operating_voltage_min_v","operating_voltage_max_v","capacity_ah","energy_kwh"}

def _valid_number(v):
    return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)

def assess(payload):
    if not isinstance(payload,dict) or set(payload)!={"asset_ref","battery","application","requirements"}:
        raise ValueError("expected asset_ref, battery, application and requirements")
    if not isinstance(payload["asset_ref"],str) or not payload["asset_ref"]:
        raise ValueError("asset_ref required")
    b,a,req=payload["battery"],payload["application"],payload["requirements"]
    if not isinstance(b,dict) or set(b)-BATTERY_FIELDS or not isinstance(a,dict) or set(a)-APP_FIELDS:
        raise ValueError("invalid battery or application fields")
    if not isinstance(req,list) or not req:
        raise ValueError("at least one sourced requirement required")
    if any(k not in b or b[k] in (None,"") for k in ("chemistry","nominal_voltage_v","capacity_ah","connector_id")):
        raise ValueError("required battery attributes missing")
    if any(not _valid_number(b[k]) or b[k]<=0 for k in ("nominal_voltage_v","capacity_ah")):
        raise ValueError("voltage and capacity must be positive finite numbers")
    if not all(isinstance(a.get(k),str) and a[k] for k in ("application_type","asset_model")):
        raise ValueError("application type and asset model required")
    if "operating_voltage_min_v" in b and "operating_voltage_max_v" in b:
        if not _valid_number(b["operating_voltage_min_v"]) or not _valid_number(b["operating_voltage_max_v"]) or b["operating_voltage_min_v"]>b["operating_voltage_max_v"]:
            raise ValueError("invalid operating voltage range")
    results=[]; flags=[]
    for i,r in enumerate(req):
        required={"attribute","operator","expected_value","unit","source_ref"}
        optional={"authority_ref"}
        if not isinstance(r,dict) or not required.issubset(r) or set(r)-required-optional:
            raise ValueError("invalid requirement record")
        if "authority_ref" in r and (not isinstance(r["authority_ref"],str) or not r["authority_ref"]):
            raise ValueError("invalid authority reference")
        attr,op,expected=r["attribute"],r["operator"],r["expected_value"]
        if attr not in BATTERY_FIELDS|APP_FIELDS or op not in {"equals","min","max","one_of"} or not isinstance(r["source_ref"],str) or not r["source_ref"] or not isinstance(r["unit"],str):
            raise ValueError("invalid requirement definition or missing source")
        actual=b.get(attr) if attr in BATTERY_FIELDS else a.get(attr)
        provenance={"source_ref":r["source_ref"]}
        if "authority_ref" in r: provenance["authority_ref"]=r["authority_ref"]
        if actual is None or actual=="":
            results.append({"index":i,"attribute":attr,"result":"missing_evidence",**provenance}); continue
        if op in {"min","max"}:
            if attr not in NUMERIC or not _valid_number(actual) or not _valid_number(expected):
                raise ValueError("min/max require numeric attributes and finite expected value")
            matched=actual>=expected if op=="min" else actual<=expected
        elif op=="one_of":
            if not isinstance(expected,list): raise ValueError("one_of requires an array")
            matched=actual in expected
        else:
            matched=actual==expected
        results.append({"index":i,"attribute":attr,"result":"match" if matched else "mismatch","actual":actual,"expected":expected,"unit":r["unit"],**provenance})
    counts={k:sum(x["result"]==k for x in results) for k in ("match","mismatch","missing_evidence")}
    if counts["mismatch"]: flags.append("one_or_more_supplied_requirements_not_matched")
    if counts["missing_evidence"]: flags.append("required_configuration_evidence_missing")
    status="mismatch_found" if counts["mismatch"] else "insufficient_evidence" if counts["missing_evidence"] else "matches_supplied_requirements"
    return {"status":status,"asset_ref":payload["asset_ref"],"requirement_results":results,"summary":counts,"flags":flags,"human_review_required":True,"verification_state":"not_verified","installation_authorised":False}
