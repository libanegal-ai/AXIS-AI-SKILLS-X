"""Documentary screening of caller-declared battery end-of-life pathways."""
from datetime import datetime

ALLOWED={"reuse","repurpose","recycle","specialist_assessment"}

def _validate_evidence(items):
    if not isinstance(items,list): raise ValueError("evidence must be an array")
    refs=set(); flags=[]
    for item in items:
        if not isinstance(item,dict) or not {"evidence_ref","evidence_type","source_ref"}.issubset(item): raise ValueError("evidence requires reference, type and source")
        if set(item)-{"evidence_ref","evidence_type","source_ref","recorded_at"}: raise ValueError("unknown evidence field")
        for k in ("evidence_ref","evidence_type","source_ref"):
            if not isinstance(item[k],str) or not item[k]: raise ValueError(k+" required")
        if item["evidence_ref"] in refs: flags.append("duplicate_evidence_reference:"+item["evidence_ref"])
        refs.add(item["evidence_ref"])
        if "recorded_at" in item:
            try: dt=datetime.fromisoformat(item["recorded_at"].replace("Z","+00:00"))
            except ValueError: raise ValueError("invalid evidence timestamp")
            if dt.tzinfo is None: raise ValueError("evidence timestamp timezone required")
    return refs,flags

def screen(payload):
    required={"asset_ref","declared_chemistry","evidence","pathway_criteria"}
    optional={"application_context","declarations"}
    if not isinstance(payload,dict) or set(payload)-required-optional or not required.issubset(payload): raise ValueError("invalid input fields")
    for k in ("asset_ref","declared_chemistry"):
        if not isinstance(payload[k],str) or not payload[k]: raise ValueError(k+" required")
    refs,flags=_validate_evidence(payload["evidence"])
    criteria=payload["pathway_criteria"]
    if not isinstance(criteria,list) or not criteria: raise ValueError("pathway_criteria must be non-empty")
    declarations=payload.get("declarations",{})
    if not isinstance(declarations,dict): raise ValueError("declarations must be an object")
    results=[]; missing=[]
    for pathway in criteria:
        if not isinstance(pathway,dict) or set(pathway)!={"pathway","requirements"} or pathway["pathway"] not in ALLOWED: raise ValueError("invalid pathway criterion")
        if not isinstance(pathway["requirements"],list): raise ValueError("requirements must be an array")
        checks=[]
        for req in pathway["requirements"]:
            if not isinstance(req,dict) or set(req)!={"attribute","expected_value"} or not isinstance(req["attribute"],str) or not req["attribute"]: raise ValueError("invalid requirement")
            attr=req["attribute"]; present=attr in declarations
            matched=present and declarations[attr]==req["expected_value"]
            checks.append({"attribute":attr,"expected_value":req["expected_value"],"declared_value":declarations.get(attr),"evidence_state":"caller_declared" if present else "missing","criteria_match":bool(matched)})
            if not present: missing.append(pathway["pathway"]+":"+attr)
        results.append({"pathway":pathway["pathway"],"checks":checks,"declaration_match":all(c["criteria_match"] for c in checks),"screening_only":True})
    if not payload["evidence"]: flags.append("no_supporting_evidence_references")
    if not declarations: flags.append("no_asset_condition_or_material_declarations")
    return {"asset_ref":payload["asset_ref"],"pathway_screening":results,"missing_evidence":sorted(set(missing)),"flags":list(dict.fromkeys(flags)),"human_review_required":True,"verification_state":"not_verified","safety_approval":False,"pathway_authorised":False}
