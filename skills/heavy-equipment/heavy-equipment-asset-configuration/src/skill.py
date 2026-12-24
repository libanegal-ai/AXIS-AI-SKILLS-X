"""AXIS Heavy Equipment: Heavy Equipment Asset & Configuration Intelligence."""
from datetime import datetime
import hashlib,json
SKILL_ID="axis.heavy-equipment.heavy-equipment-asset-configuration"
ASSESSMENT_TYPE="equipment_configuration"
ALLOWED_PURPOSES={"equipment_configuration","evidence_summary","human_review"}
FORBIDDEN_KEYS={"actuator_command","control_signal","movement_authority","safety_interlock_override","remote_start","remote_stop","person_name","biometric_template","face_image"}
REQUIRED={"tenant_ref","asset_ref","source_ref","observed_at","evidence_refs"}
def assess(record,*,tenant_ref,purpose="equipment_configuration"):
    if not isinstance(record,dict): raise ValueError("record must be an object")
    if not isinstance(tenant_ref,str) or not tenant_ref.strip(): raise ValueError("tenant_ref is required")
    if purpose not in ALLOWED_PURPOSES: raise ValueError("purpose is not allowlisted")
    if FORBIDDEN_KEYS.intersection(record): raise ValueError("control or disallowed personal-data fields are prohibited")
    missing=REQUIRED.difference(record)
    if missing: raise ValueError("missing required fields: "+",".join(sorted(missing)))
    for k in ("tenant_ref","asset_ref","source_ref"):
        if not isinstance(record[k],str) or not record[k].strip(): raise ValueError(k+" must be non-empty")
    if record["tenant_ref"]!=tenant_ref: raise ValueError("tenant scope mismatch")
    refs=record["evidence_refs"]
    if not isinstance(refs,list) or not refs or not all(isinstance(x,str) and x.strip() for x in refs): raise ValueError("evidence_refs must contain non-empty references")
    try: stamp=datetime.fromisoformat(record["observed_at"].replace("Z","+00:00"))
    except (TypeError,ValueError,AttributeError): raise ValueError("observed_at must be ISO-8601")
    if stamp.tzinfo is None or stamp.utcoffset() is None: raise ValueError("observed_at timezone required")
    raw=json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=False)
    return {"skill_id":SKILL_ID,"assessment_type":ASSESSMENT_TYPE,"tenant_ref":tenant_ref,"asset_ref":record["asset_ref"],"source_ref":record["source_ref"],"evidence_refs":list(refs),"observed_at":record["observed_at"],"result_class":"INFORMATIONAL","human_review_required":True,"operational_control_issued":False,"record_sha256":hashlib.sha256(raw.encode()).hexdigest()}
