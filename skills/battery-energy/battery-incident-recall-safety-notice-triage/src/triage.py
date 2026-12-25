"""Read-only structuring of caller-supplied battery incidents and notices."""
from datetime import datetime

NOTICE_TYPES={"recall","safety_notice","service_bulletin","incident_report","other"}
NOTICE_FIELDS={"notice_ref","notice_type","issuer_name","source_ref","published_at","effective_at","status_label","urgency_label","summary","affected_identifiers","evidence_refs","jurisdiction","retrieved_at","coverage_note","authority_ref"}

def _dt(value):
    try: result=datetime.fromisoformat(value.replace("Z","+00:00"))
    except (ValueError,AttributeError): raise ValueError("timestamp must be ISO-8601")
    if result.tzinfo is None: raise ValueError("timestamp timezone required")
    return result

def triage(payload):
    if not isinstance(payload,dict) or set(payload)!={"notices","assets"}: raise ValueError("expected notices and assets")
    if not isinstance(payload["notices"],list) or not isinstance(payload["assets"],list): raise ValueError("notices and assets must be arrays")
    flags=[]; notices=[]; matches=[]; seen=set()
    asset_rows=[]
    for asset in payload["assets"]:
        if not isinstance(asset,dict) or set(asset)!={"asset_ref","identifiers"}: raise ValueError("invalid asset record")
        if not isinstance(asset["asset_ref"],str) or not asset["asset_ref"] or not isinstance(asset["identifiers"],list): raise ValueError("invalid asset reference or identifiers")
        if any(not isinstance(x,str) or not x for x in asset["identifiers"]): raise ValueError("invalid asset identifier")
        asset_rows.append(asset)
    for notice in payload["notices"]:
        if not isinstance(notice,dict) or set(notice)-NOTICE_FIELDS: raise ValueError("invalid notice fields")
        required={"notice_ref","notice_type","issuer_name","source_ref","published_at","summary"}
        if not required.issubset(notice): raise ValueError("missing required notice fields")
        for key in ("notice_ref","issuer_name","source_ref","summary"):
            if not isinstance(notice[key],str) or not notice[key]: raise ValueError(key+" required")
        if notice["notice_type"] not in NOTICE_TYPES: raise ValueError("unsupported notice type")
        published=_dt(notice["published_at"])
        effective=_dt(notice["effective_at"]) if notice.get("effective_at") else None
        if effective and effective<published: flags.append("effective_before_publication:"+notice["notice_ref"])
        if notice["notice_ref"] in seen: flags.append("duplicate_notice_reference:"+notice["notice_ref"])
        seen.add(notice["notice_ref"])
        ids=notice.get("affected_identifiers",[])
        evidence=notice.get("evidence_refs",[])
        for values,label in ((ids,"affected_identifiers"),(evidence,"evidence_refs")):
            if not isinstance(values,list) or any(not isinstance(x,str) or not x for x in values): raise ValueError("invalid "+label)
        if not evidence: flags.append("notice_evidence_reference_missing:"+notice["notice_ref"])
        if not ids: flags.append("affected_identifiers_not_supplied:"+notice["notice_ref"])
        row={k:notice[k] for k in notice if k in NOTICE_FIELDS}
        row["published_at"]=published.isoformat()
        if effective: row["effective_at"]=effective.isoformat()
        notices.append(row)
        for asset in asset_rows:
            common=sorted(set(ids).intersection(asset["identifiers"]))
            if common:
                matches.append({"notice_ref":notice["notice_ref"],"asset_ref":asset["asset_ref"],"matching_identifiers":common,"match_type":"exact_caller_supplied_identifier_candidate","verification_state":"not_verified"})
    if not notices: flags.append("no_notice_records_supplied")
    if not asset_rows: flags.append("no_asset_records_supplied")
    return {"notice_records":notices,"candidate_matches":matches,"flags":list(dict.fromkeys(flags)),"human_review_required":True,"verification_state":"not_verified","safety_decision":"not_provided","notice_authenticity_verified":False,"unmatched_assets_may_be_affected":True}
