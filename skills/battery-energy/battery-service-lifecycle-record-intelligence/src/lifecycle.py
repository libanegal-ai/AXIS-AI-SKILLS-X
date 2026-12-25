"""Read-only battery service and lifecycle event structuring."""
from datetime import datetime

EVENT_TYPES={"inspection","maintenance","repair","component_replacement","installation","commissioning","transfer_claim","retirement","recycling","other"}
ALLOWED={"event_ref","event_type","occurred_at","recorded_at","source_ref","provider_ref","description","component_ref","warranty_ref","custody_claim","ownership_claim","evidence_refs","authority_ref"}
REQUIRED={"event_ref","event_type","occurred_at","recorded_at","source_ref","provider_ref","description"}

def _dt(value):
    try: dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    except (ValueError,AttributeError): raise ValueError("timestamp must be ISO-8601")
    if dt.tzinfo is None: raise ValueError("timestamp timezone required")
    return dt

def assess(payload):
    if not isinstance(payload,dict) or set(payload)!={"asset_ref","events"}: raise ValueError("expected asset_ref and events")
    if not isinstance(payload["asset_ref"],str) or not payload["asset_ref"]: raise ValueError("asset_ref required")
    events=payload["events"]
    if not isinstance(events,list) or not events: raise ValueError("at least one event required")
    rows=[]; flags=[]; seen={}
    for i,e in enumerate(events):
        if not isinstance(e,dict) or set(e)-ALLOWED or not REQUIRED.issubset(e): raise ValueError("invalid event fields")
        for k in ("event_ref","source_ref","provider_ref","description"):
            if not isinstance(e[k],str) or not e[k]: raise ValueError(k+" required")
        if "authority_ref" in e and (not isinstance(e["authority_ref"],str) or not e["authority_ref"]): raise ValueError("invalid authority reference")
        if e["event_type"] not in EVENT_TYPES: raise ValueError("unsupported event type")
        occurred,recorded=_dt(e["occurred_at"]),_dt(e["recorded_at"])
        if recorded<occurred: flags.append("recorded_before_event_occurrence:"+e["event_ref"])
        if e["event_ref"] in seen: flags.append("duplicate_event_reference:"+e["event_ref"])
        else: seen[e["event_ref"]]=i
        evidence=e.get("evidence_refs",[])
        if not isinstance(evidence,list) or any(not isinstance(x,str) or not x for x in evidence): raise ValueError("invalid evidence references")
        if not evidence: flags.append("event_evidence_reference_missing:"+e["event_ref"])
        if e["event_type"] in {"repair","component_replacement","inspection","maintenance"} and not e.get("component_ref"):
            flags.append("component_reference_missing:"+e["event_ref"])
        row={"event_ref":e["event_ref"],"event_type":e["event_type"],"occurred_at":occurred.isoformat(),"recorded_at":recorded.isoformat(),"source_ref":e["source_ref"],"provider_ref":e["provider_ref"],"description":e["description"],"evidence_refs":evidence}
        for k in ("component_ref","warranty_ref","custody_claim","ownership_claim","authority_ref"):
            if k in e: row[k]=e[k]
        rows.append(row)
    ordered=sorted(rows,key=lambda x:x["occurred_at"])
    for previous,current in zip(ordered,ordered[1:]):
        if current["occurred_at"]<previous["occurred_at"]: flags.append("event_chronology_conflict")
    types={k:sum(r["event_type"]==k for r in rows) for k in sorted(EVENT_TYPES) if any(r["event_type"]==k for r in rows)}
    return {"status":"review_required" if flags else "structured","asset_ref":payload["asset_ref"],"event_records":rows,"summary":{"event_count":len(rows),"event_type_counts":types},"flags":list(dict.fromkeys(flags)),"human_review_required":True,"verification_state":"not_verified","ownership_verified":False,"warranty_determined":False}
