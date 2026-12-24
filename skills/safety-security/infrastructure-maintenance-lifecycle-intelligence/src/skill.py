"""AXIS infrastructure digital-twin evidence Skill; read-only reference implementation."""
from datetime import datetime
import hashlib,json
SKILL_ID="axis.safety_security.infrastructure-maintenance-lifecycle-intelligence"
ASSESSMENT_TYPE="infrastructure_maintenance_lifecycle_intelligence"
FORBIDDEN_KEYS=set(["person_name","national_id","passport_number","face_image","biometric_template","continuous_gps_track","credential_secret","password","private_key","api_token","actuator_command","control_signal","safety_interlock_override","remote_unlock","remote_shutdown","fire_suppression_command","alarm_disable_command","network_write","control_plane_write"])
REQUIRED={"tenant_ref","asset_ref","site_ref","source_ref","observed_at","evidence_refs","attributes"}
def assess(record,*,tenant_ref):
 if not isinstance(record,dict): raise ValueError("record must be an object")
 if not isinstance(tenant_ref,str) or not tenant_ref.strip(): raise ValueError("tenant_ref is required")
 if FORBIDDEN_KEYS.intersection(record): raise ValueError("personal, credential or control fields are prohibited")
 missing=REQUIRED.difference(record)
 if missing: raise ValueError("missing required fields: "+",".join(sorted(missing)))
 for f in ("tenant_ref","asset_ref","site_ref","source_ref"):
  if not isinstance(record.get(f),str) or not record[f].strip(): raise ValueError(f+" must be a non-empty string")
 if record["tenant_ref"]!=tenant_ref: raise ValueError("tenant scope mismatch")
 try: stamp=datetime.fromisoformat(record["observed_at"].replace("Z","+00:00"))
 except (TypeError,ValueError,AttributeError): raise ValueError("observed_at must be ISO-8601")
 if stamp.tzinfo is None or stamp.utcoffset() is None: raise ValueError("observed_at must include timezone")
 evidence=record["evidence_refs"]
 if not isinstance(evidence,list) or not 1<=len(evidence)<=100 or len(set(evidence))!=len(evidence) or any(not isinstance(x,str) or not x.strip() for x in evidence): raise ValueError("evidence_refs must contain 1..100 unique references")
 attrs=record["attributes"]
 if not isinstance(attrs,dict) or not 1<=len(attrs)<=64: raise ValueError("attributes must contain 1..64 fields")
 for k,v in attrs.items():
  if not isinstance(k,str) or not k.strip() or isinstance(v,(dict,list)): raise ValueError("attributes must be flat scalar values")
 rels=record.get("relationships",[])
 if not isinstance(rels,list) or len(rels)>500: raise ValueError("relationships must contain at most 500 entries")
 for rel in rels:
  if not isinstance(rel,dict) or set(rel)-{"target_ref","relationship_type","evidence_ref"}: raise ValueError("relationship shape is invalid")
  if not isinstance(rel.get("target_ref"),str) or not rel["target_ref"].strip() or not isinstance(rel.get("relationship_type"),str) or not rel["relationship_type"].strip(): raise ValueError("relationship target and type are required")
  if rel.get("evidence_ref") is not None and rel["evidence_ref"] not in evidence: raise ValueError("relationship evidence must be included in evidence_refs")
 raw=json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 return {"skill_id":SKILL_ID,"assessment_type":ASSESSMENT_TYPE,"tenant_ref":tenant_ref,"asset_ref":record["asset_ref"],"site_ref":record["site_ref"],"source_ref":record["source_ref"],"observed_at":record["observed_at"],"evidence_refs":list(evidence),"assessment_status":"REVIEW_REQUIRED" if rels or record.get("observations") else "ACCEPTED_FOR_REVIEW","result_class":"INFORMATIONAL","human_review_required":True,"automated_action_issued":False,"record_sha256":hashlib.sha256(raw.encode("utf-8")).hexdigest()}
