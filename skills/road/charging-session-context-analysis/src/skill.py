"""Charging Session Context Analysis — read-only descriptive Skill."""
import datetime, math
def obj(v,keys):
 if not isinstance(v,dict) or set(v)!=set(keys): raise ValueError("object_fields_mismatch")
 return v
def txt(v):
 if not isinstance(v,str) or not v.strip() or len(v)>512: raise ValueError("text_invalid")
 return v.strip()
def stamp(v):
 if not isinstance(v,str): raise ValueError("timestamp_invalid")
 try: d=datetime.datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError: raise ValueError("timestamp_invalid") from None
 if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timestamp_timezone_required")
 return d
def run(p):
 p=obj(p,{"request_id","sessions"}); rid=txt(p["request_id"])
 if not isinstance(p["sessions"],list) or len(p["sessions"])>10000: raise ValueError("sessions_invalid")
 out=[]
 for x in p["sessions"]:
  x=obj(x,{"session_ref","asset_ref","energy_kwh","duration_minutes","started_at","ended_at","source_ref"})
  energy=x["energy_kwh"]; mins=x["duration_minutes"]
  if isinstance(energy,bool) or not isinstance(energy,(int,float)) or not math.isfinite(energy) or energy<0: raise ValueError("energy_kwh_invalid")
  if isinstance(mins,bool) or not isinstance(mins,(int,float)) or not math.isfinite(mins) or mins<=0: raise ValueError("duration_minutes_invalid")
  start=stamp(x["started_at"]); end=stamp(x["ended_at"])
  if start.utcoffset()!=end.utcoffset() and start.astimezone(datetime.timezone.utc)>end.astimezone(datetime.timezone.utc): raise ValueError("session_time_order_invalid")
  seconds=(end.astimezone(datetime.timezone.utc)-start.astimezone(datetime.timezone.utc)).total_seconds()
  if seconds<=0: raise ValueError("session_time_order_invalid")
  out.append({"session_ref":txt(x["session_ref"]),"asset_ref":txt(x["asset_ref"]),"energy_kwh":energy,"duration_minutes":mins,"average_power_kw":round(float(energy)/(float(mins)/60),4),"started_at":start.isoformat(),"ended_at":end.isoformat(),"source_ref":txt(x["source_ref"])})
 return {"request_id":rid,"skill_id":"axis.road.charging-session-context-analysis","skill_version":"0.1.0","sessions":out,"session_count":len(out),"battery_health_assessed":False,"charging_safety_assessed":False,"charger_control_action":"none","human_review_required":True,"limitations":["Caller-supplied energy and duration are not meter-calibrated or independently verified.","No battery health, thermal risk, compatibility, charging safety or charger control is assessed."]}
