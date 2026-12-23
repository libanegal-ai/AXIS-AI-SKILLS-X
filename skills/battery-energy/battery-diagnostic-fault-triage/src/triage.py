"""Read-only structuring of caller-supplied battery diagnostic observations."""
from datetime import datetime

def _timestamp(value):
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        raise ValueError("observed_at must be ISO-8601")
    if dt.tzinfo is None:
        raise ValueError("observed_at timezone required")
    return dt.isoformat()

def triage(payload):
    allowed={"asset_ref","application","observations","mapping_rules"}
    required={"asset_ref","application","observations"}
    if not isinstance(payload,dict) or set(payload)-allowed or not required.issubset(payload):
        raise ValueError("invalid input fields")
    if not payload["asset_ref"] or not payload["application"]:
        raise ValueError("asset_ref and application are required")
    if not isinstance(payload["observations"],list) or not payload["observations"]:
        raise ValueError("at least one observation required")
    rules={}
    for rule in payload.get("mapping_rules",[]):
        if set(rule)-{"fault_code","triage_label","evidence_required"} or not {"fault_code","triage_label"}.issubset(rule):
            raise ValueError("invalid mapping rule")
        if not rule["fault_code"] or not rule["triage_label"] or rule["fault_code"] in rules:
            raise ValueError("empty or duplicate mapping rule")
        rules[rule["fault_code"]]={"triage_label":rule["triage_label"],"evidence_required":rule.get("evidence_required",[])}
    records=[]
    for index,item in enumerate(payload["observations"]):
        allowed_obs={"fault_code","observed_at","source_ref","description","severity_label","subsystem","status"}
        required_obs={"fault_code","observed_at","source_ref"}
        if not isinstance(item,dict) or set(item)-allowed_obs or not required_obs.issubset(item):
            raise ValueError("invalid observation fields")
        if not item["fault_code"] or not item["source_ref"]:
            raise ValueError("fault_code and source_ref are required")
        records.append({"record_index":index,"fault_code":item["fault_code"],"observed_at":_timestamp(item["observed_at"]),"source_ref":item["source_ref"],"description":item.get("description"),"severity_label":item.get("severity_label"),"subsystem":item.get("subsystem"),"status":item.get("status")})
    grouped={}
    for record in records:
        grouped.setdefault(record["fault_code"],[]).append(record)
    groups=[]; flags=[]; checklist=[]
    for code,items in sorted(grouped.items()):
        descriptions={x["description"] for x in items if x["description"] is not None}
        severities={x["severity_label"] for x in items if x["severity_label"] is not None}
        rule=rules.get(code)
        if len(descriptions)>1: flags.append("conflicting_descriptions:"+code)
        if len(severities)>1: flags.append("conflicting_severity_labels:"+code)
        if len(items)>1: flags.append("repeated_fault_code:"+code)
        if not rule: flags.append("unmapped_fault_code:"+code)
        else: checklist.extend(rule["evidence_required"])
        groups.append({"fault_code":code,"record_count":len(items),"source_record_indices":[x["record_index"] for x in items],"caller_mapping":rule})
    checklist=list(dict.fromkeys(checklist))
    status="review_required" if flags else "structured"
    return {"status":status,"asset_ref":payload["asset_ref"],"records":records,"groups":groups,"flags":flags,"evidence_checklist":checklist,"human_review_required":True,"verification_state":"not_verified","safety_decision":"not_provided"}
