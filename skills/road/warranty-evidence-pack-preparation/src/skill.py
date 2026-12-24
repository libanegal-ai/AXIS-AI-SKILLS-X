"""Warranty Evidence Pack Preparation — read-only reference Skill."""
def obj(v,keys):
 if not isinstance(v,dict) or set(v)!=set(keys): raise ValueError("object_fields_mismatch")
 return v
def txt(v):
 if not isinstance(v,str) or not v.strip() or len(v)>512: raise ValueError("text_invalid")
 return v.strip()
def run(p):
 p=obj(p,{"request_id","asset_ref","evidence","required_evidence_types"}); rid=txt(p["request_id"]); asset=txt(p["asset_ref"])
 ev=p["evidence"]; req=p["required_evidence_types"]
 if not isinstance(ev,list) or len(ev)>1000: raise ValueError("evidence_invalid")
 if not isinstance(req,list) or any(not isinstance(v,str) or not v.strip() for v in req): raise ValueError("required_types_invalid")
 items=[]
 for x in ev:
  x=obj(x,{"evidence_ref","evidence_type","source_ref"})
  items.append({"evidence_ref":txt(x["evidence_ref"]),"evidence_type":txt(x["evidence_type"]),"source_ref":txt(x["source_ref"])})
 missing=sorted(set(req)-{x["evidence_type"] for x in items})
 return {"request_id":rid,"skill_id":"axis.road.warranty-evidence-pack-preparation","skill_version":"0.1.0","asset_ref":asset,"evidence_items":items,"missing_evidence_types":missing,"pack_status":"incomplete" if missing else "checklist_complete_pending_review","warranty_entitlement_determined":False,"human_review_required":True,"limitations":["Checklist completeness does not establish warranty validity or entitlement.","Evidence authenticity, policy terms, exclusions and causation are not assessed."]}
