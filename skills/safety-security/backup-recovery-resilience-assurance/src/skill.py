"""AXIS defensive cyber evidence review only."""
from datetime import datetime
import hashlib,json
SKILL_ID="axis.safety_security.backup-recovery-resilience-assurance"
ASSESSMENT_TYPE="backup_recovery_resilience_assurance"
FORBIDDEN_KEYS=set(["credential_secret","password","private_key","api_token","credential_dump","exploit_payload","malware_payload","remote_shell","persistence_command","exfiltration_target","privilege_escalation_command","unauthorised_scan_target","actuator_command","remote_unlock","remote_shutdown","face_image","biometric_template","person_name","national_id"])
REQUIRED={"tenant_ref","subject_ref","source_ref","observed_at","evidence_refs","observations"}
def assess(record,*,tenant_ref):
 if not isinstance(record,dict): raise ValueError("record must be an object")
 if not isinstance(tenant_ref,str) or not tenant_ref.strip(): raise ValueError("tenant_ref is required")
 if FORBIDDEN_KEYS.intersection(record): raise ValueError("credential, offensive, personal or control fields are prohibited")
 missing=REQUIRED.difference(record)
 if missing: raise ValueError("missing required fields: "+",".join(sorted(missing)))
 for f in ("tenant_ref","subject_ref","source_ref"):
  if not isinstance(record.get(f),str) or not record[f].strip(): raise ValueError(f+" must be a non-empty string")
 if record["tenant_ref"]!=tenant_ref: raise ValueError("tenant scope mismatch")
 try: stamp=datetime.fromisoformat(record["observed_at"].replace("Z","+00:00"))
 except (TypeError,ValueError,AttributeError): raise ValueError("observed_at must be ISO-8601")
 if stamp.tzinfo is None or stamp.utcoffset() is None: raise ValueError("observed_at must include timezone")
 ev=record["evidence_refs"];obs=record["observations"]
 if not isinstance(ev,list) or not 1<=len(ev)<=100 or any(not isinstance(x,str) or not x.strip() for x in ev): raise ValueError("evidence_refs must contain 1..100 non-empty references")
 if not isinstance(obs,list) or not 1<=len(obs)<=100: raise ValueError("observations must contain 1..100 entries")
 top=0
 for x in obs:
  if not isinstance(x,dict) or set(x)-{"observation_code","severity","evidence_ref","note"}: raise ValueError("observation shape is invalid")
  if not isinstance(x.get("observation_code"),str) or not x["observation_code"].strip(): raise ValueError("observation_code is required")
  n=x.get("severity")
  if isinstance(n,bool) or not isinstance(n,int) or not 1<=n<=5: raise ValueError("severity must be an integer from 1 to 5")
  if x.get("evidence_ref") not in ev: raise ValueError("every observation must reference supplied evidence")
  top=max(top,n)
 band="ROUTINE" if top<=1 else "ELEVATED" if top==2 else "HIGH" if top<=4 else "CRITICAL"
 raw=json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 return {"skill_id":SKILL_ID,"assessment_type":ASSESSMENT_TYPE,"tenant_ref":tenant_ref,"subject_ref":record["subject_ref"],"source_ref":record["source_ref"],"evidence_refs":list(ev),"observed_at":record["observed_at"],"priority_band":band,"observation_count":len(obs),"result_class":"INFORMATIONAL","human_review_required":True,"automated_action_issued":False,"record_sha256":hashlib.sha256(raw.encode()).hexdigest()}
