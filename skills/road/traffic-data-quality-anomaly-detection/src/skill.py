"""AXIS aggregate road-traffic data quality checks; no operational traffic decisions."""
from datetime import datetime
from hashlib import sha256
import json, math

def assess_observations(observations, *, tenant_ref, purpose="data_quality_review"):
    if not isinstance(tenant_ref,str) or not tenant_ref.strip():
        raise ValueError("tenant_ref is required")
    if purpose != "data_quality_review":
        raise ValueError("unsupported purpose")
    if not isinstance(observations,list) or not 1 <= len(observations) <= 500:
        raise ValueError("observations must contain 1..500 aggregate records")
    seen=set(); parsed=[]; issues=[]
    for i,row in enumerate(observations):
        if not isinstance(row,dict): raise ValueError("each observation must be an object")
        required={"segment_ref","window_start","window_end","vehicle_count","source_ref"}
        if required-row.keys(): raise ValueError(f"observation {i} missing required fields")
        forbidden={"vehicle_id","registration_number","driver_id","person_id","device_id","face_embedding"}
        if forbidden.intersection(row): raise ValueError("individual identifiers are not accepted")
        for k in ("segment_ref","source_ref"):
            if not isinstance(row[k],str) or not row[k].strip(): raise ValueError(f"{k} must be non-empty")
        try:
            start=datetime.fromisoformat(row["window_start"].replace("Z","+00:00"))
            end=datetime.fromisoformat(row["window_end"].replace("Z","+00:00"))
            if start.tzinfo is None or end.tzinfo is None or end<=start: raise ValueError()
        except (ValueError,AttributeError,TypeError):
            raise ValueError("timestamps must be timezone-aware and window positive")
        count=row["vehicle_count"]
        if not isinstance(count,int) or isinstance(count,bool) or count<0: raise ValueError("vehicle_count must be non-negative integer")
        key=(row["segment_ref"],start.isoformat(),end.isoformat(),row["source_ref"])
        if key in seen: issues.append({"index":i,"code":"DUPLICATE_OBSERVATION_KEY"})
        seen.add(key)
        parsed.append((i,row,start,end,count))
    ordered=sorted(parsed,key=lambda x:(x[2],x[1],x[0]))
    for j,(i,row,start,end,count) in enumerate(ordered):
        if j and ordered[j-1][1]["segment_ref"]==row["segment_ref"]:
            prev=ordered[j-1]
            if start < prev[3]:
                issues.append({"index":i,"code":"OVERLAPPING_TIME_WINDOW"})
        if count==0:
            issues.append({"index":i,"code":"ZERO_COUNT_REVIEW"})
    payload=json.dumps(observations,sort_keys=True,separators=(",",":"),ensure_ascii=False)
    return {
      "purpose":purpose,"records_received":len(observations),
      "records_accepted_for_quality_review":len(observations),
      "quality_issue_count":len(issues),"issues":issues,
      "source_records_sha256":sha256(payload.encode()).hexdigest(),
      "review_status":"human_review_required",
      "limitations":[
        "checks structural consistency only; does not establish source truth or sensor accuracy",
        "zero counts and overlapping windows are review flags, not proof of faults",
        "no individual tracking, identification, camera analysis or live feeds",
        "no congestion, incident, safety, enforcement or traffic-control conclusions",
        "host must enforce tenant isolation, lawful purpose, privacy and retention"
      ]
    }
