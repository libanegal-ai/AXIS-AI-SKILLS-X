"""Recall Notice Applicability Triage — read-only reference Skill."""
import datetime
def obj(v,keys):
 if not isinstance(v,dict) or set(v)!=set(keys): raise ValueError("object_fields_mismatch")
 return v
def txt(v,maximum=2000):
 if not isinstance(v,str) or not v.strip() or len(v)>maximum: raise ValueError("text_invalid")
 return v.strip()
def run(p):
 p=obj(p,{"request_id","asset_ref","configuration_refs","notice"}); rid=txt(p["request_id"]); asset=txt(p["asset_ref"])
 cfg=p["configuration_refs"]
 if not isinstance(cfg,list) or any(not isinstance(v,str) or not v.strip() for v in cfg): raise ValueError("configuration_refs_invalid")
 n=obj(p["notice"],{"notice_ref","source_ref","target_configuration_refs","published_date"})
 targets=n["target_configuration_refs"]
 if not isinstance(targets,list) or any(not isinstance(v,str) or not v.strip() for v in targets): raise ValueError("target_refs_invalid")
 date=txt(n["published_date"])
 try: datetime.date.fromisoformat(date)
 except ValueError: raise ValueError("published_date_invalid") from None
 matches=sorted(set(cfg).intersection(targets))
 return {"request_id":rid,"skill_id":"axis.road.recall-notice-applicability-triage","skill_version":"0.1.0","asset_ref":asset,"notice_ref":txt(n["notice_ref"]),"source_ref":txt(n["source_ref"]),"exact_configuration_reference_matches":matches,"status":"potential_reference_match_review" if matches else "no_exact_match_not_exclusion","recall_applicability_determined":False,"human_review_required":True,"review_questions":["Confirm notice authenticity and current status with authoritative issuer.","Human reviewer must determine applicability using complete authoritative records."],"limitations":["Exact caller-supplied references only; no VIN decoding or OEM database.","No recall applicability, safety risk or repair instruction determined."]}
