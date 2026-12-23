"""Read-only evidence completeness preparation for battery claims."""
from datetime import datetime

CLAIM_TYPES={"warranty","insurance","goodwill","other"}

def _timestamp(value):
    try: dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    except (ValueError,AttributeError): raise ValueError("recorded_at must be ISO-8601")
    if dt.tzinfo is None: raise ValueError("recorded_at timezone required")
    return dt

def prepare(payload):
    required={"claim_ref","claim_type","asset_ref","source_ref","required_evidence","provided_evidence"}
    optional={"policy_or_warranty_ref"}
    if not isinstance(payload,dict) or set(payload)-required-optional or not required.issubset(payload):
        raise ValueError("invalid claim fields")
    for key in ("claim_ref","asset_ref","source_ref"):
        if not isinstance(payload[key],str) or not payload[key]: raise ValueError(key+" required")
    if payload["claim_type"] not in CLAIM_TYPES: raise ValueError("unsupported claim_type")
    req=payload["required_evidence"]
    provided=payload["provided_evidence"]
    if not isinstance(req,list) or any(not isinstance(x,str) or not x for x in req): raise ValueError("invalid required_evidence")
    if len(req)!=len(set(req)): raise ValueError("duplicate required evidence type")
    if not isinstance(provided,list): raise ValueError("provided_evidence must be array")
    flags=[]; items=[]; refs=set(); types=set()
    for item in provided:
        if not isinstance(item,dict) or set(item)-{"evidence_ref","evidence_type","source_ref","recorded_at","event_ref","description"}:
            raise ValueError("invalid evidence item fields")
        if not {"evidence_ref","evidence_type","source_ref","recorded_at"}.issubset(item):
            raise ValueError("missing evidence item fields")
        for key in ("evidence_ref","evidence_type","source_ref"):
            if not isinstance(item[key],str) or not item[key]: raise ValueError(key+" required")
        _timestamp(item["recorded_at"])
        if item["evidence_ref"] in refs: flags.append("duplicate_evidence_reference:"+item["evidence_ref"])
        refs.add(item["evidence_ref"]); types.add(item["evidence_type"])
        items.append(dict(item))
    missing=sorted(set(req)-types)
    for kind in missing: flags.append("required_evidence_missing:"+kind)
    if not payload.get("policy_or_warranty_ref"): flags.append("policy_or_warranty_reference_missing")
    if not items: flags.append("no_evidence_items_supplied")
    return {"claim_ref":payload["claim_ref"],"claim_type":payload["claim_type"],"asset_ref":payload["asset_ref"],"evidence_items":items,"missing_evidence_types":missing,"summary":{"required_evidence_type_count":len(req),"provided_evidence_item_count":len(items),"distinct_provided_evidence_type_count":len(types),"checklist_complete":not missing},"flags":list(dict.fromkeys(flags)),"human_review_required":True,"verification_state":"not_verified","coverage_determined":False,"claim_validity_determined":False}
