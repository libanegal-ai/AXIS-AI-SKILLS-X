"""Transparent arithmetic on caller-supplied battery market comparables."""
from datetime import date, datetime, timezone
from statistics import median

def _date(value):
    try: d=datetime.fromisoformat(value.replace("Z","+00:00"))
    except (ValueError,AttributeError): raise ValueError("observed_at must be ISO-8601")
    if d.tzinfo is None: raise ValueError("observed_at timezone required")
    return d

def analyse(payload):
    required={"asset_ref","currency","comparables"}
    optional={"valuation_date","rated_capacity_kwh","observed_capacity_kwh","adjustment_factor","stale_after_days"}
    if not isinstance(payload,dict) or set(payload)-required-optional or not required.issubset(payload): raise ValueError("invalid valuation fields")
    if not isinstance(payload["asset_ref"],str) or not payload["asset_ref"]: raise ValueError("asset_ref required")
    currency=payload["currency"]
    if not isinstance(currency,str) or len(currency)!=3 or not currency.isalpha() or currency.upper()!=currency: raise ValueError("currency must be ISO-style uppercase code")
    valuation_date=date.fromisoformat(payload["valuation_date"]) if payload.get("valuation_date") else date.today()
    factor=payload.get("adjustment_factor",1.0)
    if isinstance(factor,bool) or not isinstance(factor,(int,float)) or not 0<factor<=2: raise ValueError("adjustment_factor must be >0 and <=2")
    stale_after=payload.get("stale_after_days",180)
    if isinstance(stale_after,bool) or not isinstance(stale_after,int) or stale_after<0: raise ValueError("invalid stale_after_days")
    comps=payload["comparables"]
    if not isinstance(comps,list) or not comps: raise ValueError("at least one comparable required")
    amounts=[]; flags=[]; refs=set(); comp_rows=[]
    for c in comps:
        if not isinstance(c,dict) or set(c)-{"comparable_ref","amount_minor","observed_at","source_ref","description"} or not {"comparable_ref","amount_minor","observed_at","source_ref"}.issubset(c): raise ValueError("invalid comparable fields")
        if not isinstance(c["comparable_ref"],str) or not c["comparable_ref"] or not isinstance(c["source_ref"],str) or not c["source_ref"]: raise ValueError("comparable and source references required")
        amount=c["amount_minor"]
        if isinstance(amount,bool) or not isinstance(amount,int) or amount<0: raise ValueError("amount_minor must be non-negative integer")
        observed=_date(c["observed_at"])
        age=(valuation_date-observed.date()).days
        if age<0: flags.append("future_dated_comparable:"+c["comparable_ref"])
        if age>stale_after: flags.append("stale_comparable:"+c["comparable_ref"])
        if c["comparable_ref"] in refs: flags.append("duplicate_comparable_reference:"+c["comparable_ref"])
        refs.add(c["comparable_ref"]); amounts.append(amount)
        comp_rows.append({"comparable_ref":c["comparable_ref"],"amount_minor":amount,"observed_at":observed.isoformat(),"source_ref":c["source_ref"],"age_days":age})
    med=median(amounts)
    adjusted=round(med*factor)
    capacity_ratio=None
    rated=payload.get("rated_capacity_kwh"); observed=payload.get("observed_capacity_kwh")
    if (rated is None)!=(observed is None): flags.append("capacity_context_incomplete")
    elif rated is not None:
        if isinstance(rated,bool) or isinstance(observed,bool) or not isinstance(rated,(int,float)) or not isinstance(observed,(int,float)) or rated<=0 or observed<0: raise ValueError("invalid capacity values")
        capacity_ratio=observed/rated
        if capacity_ratio>1: flags.append("observed_capacity_exceeds_rated_capacity")
    if len(amounts)<3: flags.append("limited_comparable_sample")
    if len(set(amounts))==1: flags.append("no_comparable_price_dispersion")
    scenario={"method":"median_of_caller_supplied_comparables","median_amount_minor":int(med),"caller_adjustment_factor":factor,"adjusted_scenario_amount_minor":adjusted,"capacity_retention_ratio":capacity_ratio,"currency_minor_units":True}
    return {"asset_ref":payload["asset_ref"],"currency":currency,"comparable_count":len(amounts),"comparable_summary":{"minimum_amount_minor":min(amounts),"median_amount_minor":int(med),"maximum_amount_minor":max(amounts),"comparable_records":comp_rows},"scenario":scenario,"flags":list(dict.fromkeys(flags)),"human_review_required":True,"verification_state":"not_verified","market_value_verified":False,"valuation_status":"insufficient_evidence" if len(amounts)<3 or any(x.startswith("future_dated") for x in flags) else "indicative_scenario_only"}
