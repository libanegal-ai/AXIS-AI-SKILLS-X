"""Evidence completeness screening; not legal applicability or compliance advice."""
from datetime import date, datetime

JURISDICTIONS={"UK-GB","UK-NI","EU","OTHER"}
APPLICABILITY={"applicable","not_applicable","requires_review"}
EVIDENCE_STATUS={"provided","missing","expired","unverified"}

def screen(p):
    required={"asset_ref","assessment_date","market_jurisdictions","product_context","legal_register","evidence"}
    optional={"carbon_data"}
    if not isinstance(p,dict) or set(p)-required-optional or not required.issubset(p): raise ValueError("invalid top-level fields")
    if not isinstance(p["asset_ref"],str) or not p["asset_ref"]: raise ValueError("asset_ref required")
    try: asof=date.fromisoformat(p["assessment_date"])
    except Exception: raise ValueError("assessment_date must be YYYY-MM-DD")
    js=p["market_jurisdictions"]
    if not isinstance(js,list) or not js or any(j not in JURISDICTIONS for j in js): raise ValueError("invalid market_jurisdictions")
    pc=p["product_context"]
    if not isinstance(pc,dict) or not {"battery_category","chemistry","market_role"}.issubset(pc) or set(pc)-{"battery_category","chemistry","market_role","capacity_kwh","destination_country"}: raise ValueError("invalid or incomplete product_context")
    evidence=p["evidence"]
    if not isinstance(evidence,list): raise ValueError("evidence must be array")
    by_type={}; flags=[]
    for e in evidence:
        if not isinstance(e,dict) or not {"evidence_id","evidence_type","source_ref","status"}.issubset(e): raise ValueError("evidence requires id, type, source and status")
        if set(e)-{"evidence_id","evidence_type","source_ref","status","recorded_at"}: raise ValueError("unknown evidence field")
        if e["status"] not in EVIDENCE_STATUS: raise ValueError("invalid evidence status")
        for k in ("evidence_id","evidence_type","source_ref"):
            if not isinstance(e[k],str) or not e[k]: raise ValueError(k+" required")
        by_type.setdefault(e["evidence_type"],[]).append(e)
        if "recorded_at" in e:
            try: dt=datetime.fromisoformat(e["recorded_at"].replace("Z","+00:00"))
            except ValueError: raise ValueError("invalid evidence timestamp")
            if dt.tzinfo is None: raise ValueError("evidence timestamp must include timezone")
    register=p["legal_register"]
    if not isinstance(register,list) or not register: raise ValueError("versioned legal_register required")
    results=[]; gaps=[]; review=False
    seen=set()
    for o in register:
        keys={"obligation_id","jurisdiction","source_title","source_reference","version","effective_from","applicability","required_evidence"}
        if not isinstance(o,dict) or not keys.issubset(o): raise ValueError("incomplete obligation record")
        if set(o)-keys-{"effective_to"}: raise ValueError("unknown obligation field")
        if o["jurisdiction"] not in JURISDICTIONS or o["applicability"] not in APPLICABILITY: raise ValueError("invalid jurisdiction/applicability")
        if not all(isinstance(o[k],str) and o[k] for k in ("obligation_id","source_title","source_reference","version")): raise ValueError("obligation source/version required")
        if o["obligation_id"] in seen: raise ValueError("duplicate obligation_id")
        seen.add(o["obligation_id"])
        try:
            start=date.fromisoformat(o["effective_from"])
            end=date.fromisoformat(o["effective_to"]) if o.get("effective_to") else None
        except ValueError: raise ValueError("invalid legal register date")
        if end and end<start: raise ValueError("effective_to precedes effective_from")
        if not isinstance(o["required_evidence"],list) or any(not isinstance(x,str) or not x for x in o["required_evidence"]): raise ValueError("required_evidence must be string array")
        if o["jurisdiction"] not in js: continue
        temporal=start<=asof and (end is None or asof<=end)
        if not temporal or o["applicability"]=="requires_review":
            review=True; state="legal_review_required"
        elif o["applicability"]=="not_applicable":
            state="register_marks_not_applicable"
        else:
            missing=[]
            for et in o["required_evidence"]:
                candidates=by_type.get(et,[])
                if not any(x["status"]=="provided" for x in candidates): missing.append(et)
            if missing:
                review=True; state="evidence_gap"; gaps.extend(o["obligation_id"]+":"+x for x in missing)
            else: state="evidence_references_present"
        results.append({"obligation_id":o["obligation_id"],"jurisdiction":o["jurisdiction"],"source_reference":o["source_reference"],"register_version":o["version"],"screening_state":state,"applicability_owner_supplied":o["applicability"]})
    if any(j=="OTHER" for j in js): flags.append("other_market_requires_country_specific_legal_register")
    if not results: flags.append("no_matching_obligations_in_supplied_register")
    if not p["legal_register"]: flags.append("legal_register_missing")
    if "carbon_data" in p and not isinstance(p["carbon_data"],dict): raise ValueError("carbon_data must be object")
    if p.get("carbon_data"):
        c=p["carbon_data"]
        if not isinstance(c,dict): raise ValueError("carbon_data must be object")
        for field in ("functional_unit","system_boundary","methodology","emission_factor_sources","reporting_period"):
            if not c.get(field): flags.append("carbon_methodology_missing:"+field)
        if c.get("verification_state")!="independently_verified": flags.append("carbon_data_not_independently_verified")
    if any(e["status"] in {"expired","unverified"} for e in evidence): flags.append("expired_or_unverified_evidence_present")
    if not evidence: flags.append("no_evidence_records")
    status="insufficient_evidence" if not results or gaps or review else "evidence_pack_screened"
    if status=="evidence_pack_screened": flags.append("screening_is_not_a_legal_compliance_determination")
    return {"asset_ref":p["asset_ref"],"assessment_status":status,"obligation_results":results,"evidence_gaps":sorted(set(gaps)),"flags":list(dict.fromkeys(flags)),"human_review_required":True,"verification_state":"not_verified","compliance_certified":False}
