"""Read-only battery test workflow and evidence structuring."""
from datetime import datetime

WORKFLOW={"planned","in_progress","completed","blocked","cancelled"}
RESULTS={"pass","fail","inconclusive","not_assessed"}

def _timestamp(value):
    try: dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    except (ValueError,AttributeError): raise ValueError("measurement timestamp must be ISO-8601")
    if dt.tzinfo is None: raise ValueError("measurement timestamp timezone required")
    return dt

def assess(payload):
    required={"test_plan_ref","asset_ref","procedure_ref","procedure_version","tests"}
    allowed=required|{"workflow_state"}
    if not isinstance(payload,dict) or set(payload)-allowed or not required.issubset(payload):
        raise ValueError("invalid test plan fields")
    for k in ("test_plan_ref","asset_ref","procedure_ref","procedure_version"):
        if not isinstance(payload[k],str) or not payload[k]: raise ValueError(k+" required")
    state=payload.get("workflow_state","planned")
    if state not in WORKFLOW: raise ValueError("invalid workflow state")
    if not isinstance(payload["tests"],list) or not payload["tests"]: raise ValueError("at least one test required")
    summaries=[]; flags=[]
    t_allowed={"test_ref","test_type","operator_ref","equipment_ref","calibration_evidence_ref","result_state","acceptance_criteria_ref","measurements","evidence_refs"}
    t_required={"test_ref","test_type","operator_ref","equipment_ref","calibration_evidence_ref","result_state","measurements","evidence_refs"}
    for i,t in enumerate(payload["tests"]):
        if not isinstance(t,dict) or set(t)-t_allowed or not t_required.issubset(t): raise ValueError("invalid test record")
        for k in ("test_ref","test_type","operator_ref","equipment_ref"):
            if not isinstance(t[k],str) or not t[k]: raise ValueError(k+" required")
        if t["result_state"] not in RESULTS: raise ValueError("invalid result state")
        if t["calibration_evidence_ref"] is not None and (not isinstance(t["calibration_evidence_ref"],str) or not t["calibration_evidence_ref"]): raise ValueError("invalid calibration evidence reference")
        if t.get("acceptance_criteria_ref") is not None and (not isinstance(t["acceptance_criteria_ref"],str) or not t["acceptance_criteria_ref"]): raise ValueError("invalid criteria reference")
        if not isinstance(t["measurements"],list) or not isinstance(t["evidence_refs"],list) or any(not isinstance(x,str) or not x for x in t["evidence_refs"]): raise ValueError("invalid measurements or evidence refs")
        if t["calibration_evidence_ref"] is None: flags.append("calibration_evidence_missing:"+t["test_ref"])
        if t["result_state"] in {"pass","fail"} and not t.get("acceptance_criteria_ref"): flags.append("acceptance_criteria_reference_missing:"+t["test_ref"])
        if not t["evidence_refs"]: flags.append("test_evidence_reference_missing:"+t["test_ref"])
        measurement_rows=[]
        for m in t["measurements"]:
            if not isinstance(m,dict) or set(m)!={"parameter","value","unit","observed_at","source_ref"}: raise ValueError("invalid measurement fields")
            if not all(isinstance(m[k],str) and m[k] for k in ("parameter","unit","source_ref")): raise ValueError("measurement provenance required")
            if isinstance(m["value"],bool) or not isinstance(m["value"],(int,float)): raise ValueError("measurement value must be numeric")
            dt=_timestamp(m["observed_at"])
            measurement_rows.append({"parameter":m["parameter"],"value":m["value"],"unit":m["unit"],"observed_at":dt.isoformat(),"source_ref":m["source_ref"]})
        if t["result_state"] in {"pass","fail"} and not measurement_rows: flags.append("result_without_measurements:"+t["test_ref"])
        summaries.append({"test_ref":t["test_ref"],"result_state":t["result_state"],"measurement_count":len(measurement_rows),"evidence_reference_count":len(t["evidence_refs"]),"measurements":measurement_rows})
    if state=="completed" and any(s["result_state"]=="not_assessed" for s in summaries): flags.append("completed_workflow_contains_not_assessed_test")
    if len({s["test_ref"] for s in summaries})!=len(summaries): flags.append("duplicate_test_reference")
    status="review_required" if flags else "structured"
    if state=="completed" and any(s["result_state"]=="inconclusive" for s in summaries): status="review_required"
    if state=="completed" and any(s["result_state"]=="not_assessed" for s in summaries): status="insufficient_evidence"
    return {"status":status,"test_plan_ref":payload["test_plan_ref"],"asset_ref":payload["asset_ref"],"workflow_state":state,"test_summaries":summaries,"flags":list(dict.fromkeys(flags)),"human_review_required":True,"verification_state":"not_verified","laboratory_accreditation_verified":False,"product_release_authorised":False}
