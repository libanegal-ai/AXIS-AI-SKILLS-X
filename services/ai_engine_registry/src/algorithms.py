"""Deterministic, evidence-bounded AXIS v0.1 analytical engines.

These are baseline algorithms, not validated domain models or safety controls.
They accept only caller-authorised evidence supplied by the host, never fetch
external data, and never issue actuation, certification or legal conclusions.
"""
from __future__ import annotations
import hashlib, math, statistics
from typing import Any, Callable, Mapping

class EngineInputError(ValueError): pass
def _num(x,name):
    if type(x) not in (int,float) or not math.isfinite(x): raise EngineInputError(name+" must be a finite number")
    return float(x)
def _arr(x,name,min_n=1):
    if not isinstance(x,list) or len(x)<min_n or len(x)>10000: raise EngineInputError(name+" must be a bounded non-empty list")
    return x
def _result(engine,value,method,evidence=(),warnings=()):
    return {"engine_id":"axis.engine."+engine,"status":"INFORMATIONAL","value":value,"method":method,
            "evidence_refs":list(evidence)[:100],"warnings":list(warnings),"human_review_required":True}
def _refs(d):
    refs=d.get("evidence_refs",[])
    if not isinstance(refs,list) or any(not isinstance(x,str) or not x or len(x)>256 for x in refs): raise EngineInputError("evidence_refs must be bounded strings")
    return refs
def _mean(xs): return statistics.fmean(_num(x,"observations") for x in _arr(xs,"observations"))
def _median(xs): return statistics.median(_num(x,"observations") for x in _arr(xs,"observations"))
def _trend(xs):
    ys=[_num(x,"observations") for x in _arr(xs,"observations",2)]
    n=len(ys); mx=(n-1)/2; my=statistics.fmean(ys)
    den=sum((i-mx)**2 for i in range(n))
    slope=sum((i-mx)*(y-my) for i,y in enumerate(ys))/den
    return slope,my
def _identity(d): 
    fields=("asset_id","manufacturer","model","serial_number")
    found={k:d[k] for k in fields if isinstance(d.get(k),str) and d[k].strip()}
    if not found: raise EngineInputError("at least one declared identity field is required")
    return _result("asset-identity-provenance",{"declared_identity":found,"source_count":len(_refs(d))},"declared-field inventory; no external identity resolution",_refs(d),["Identity is not independently verified"])
def _battery_health(d):
    measured=_num(d.get("measured_capacity_ah"),"measured_capacity_ah"); rated=_num(d.get("rated_capacity_ah"),"rated_capacity_ah")
    if measured<0 or rated<=0 or measured>rated*1.5: raise EngineInputError("capacity values outside accepted input bounds")
    return _result("battery-health-estimation",{"capacity_ratio":round(measured/rated,6),"capacity_percent":round(100*measured/rated,2)},"measured capacity / declared rated capacity",_refs(d),["Capacity ratio is not a complete SOH or safety determination; chemistry and test protocol matter"])
def _diagnostics(d):
    codes=_arr(d.get("diagnostic_codes"),"diagnostic_codes")
    clean=sorted(set(str(x).strip() for x in codes if isinstance(x,str) and x.strip()))
    if not clean: raise EngineInputError("at least one diagnostic code is required")
    return _result("battery-diagnostics",{"codes":clean,"unique_count":len(clean)},"deduplicated diagnostic evidence",_refs(d),["No fault diagnosis is asserted without validated code definitions"])
def _failure(d):
    slope,mean=_trend(d.get("observations"))
    return _result("predictive-failure",{"trend_per_interval":round(slope,6),"mean":round(mean,6),"direction":"increasing" if slope>0 else "decreasing" if slope<0 else "flat"},"ordinary least-squares trend over ordered observations",_refs(d),["Not a calibrated probability or failure-time prediction"])
def _thermal(d):
    t=_num(d.get("observed_temperature"),"observed_temperature"); lo=_num(d.get("manufacturer_min"),"manufacturer_min"); hi=_num(d.get("manufacturer_max"),"manufacturer_max")
    if lo>=hi: raise EngineInputError("manufacturer bounds must be ordered")
    return _result("thermal-context-risk",{"observed":t,"declared_range":[lo,hi],"outside_declared_range":t<lo or t>hi},"comparison to supplied manufacturer/application bounds",_refs(d),["No generic thermal threshold is applied; confirm source, sensor calibration and approved procedure"])
def _degradation(d):
    slope,mean=_trend(d.get("capacity_history"))
    return _result("battery-degradation",{"capacity_change_per_interval":round(slope,6),"mean_capacity":round(mean,6)},"linear trend over supplied capacity history",_refs(d),["Forecast assumes comparable tests and stable operating context"])
def _rul(d):
    rate=_num(d.get("degradation_per_interval"),"degradation_per_interval"); current=_num(d.get("current_metric"),"current_metric"); limit=_num(d.get("declared_service_limit"),"declared_service_limit")
    if rate<=0 or current<=limit: raise EngineInputError("positive degradation rate and current metric above declared limit required")
    return _result("remaining-useful-life",{"estimated_intervals":round((current-limit)/rate,3)},"distance to supplied service limit divided by supplied degradation rate",_refs(d),["Illustrative interval estimate; not a certified life or maintenance release"])
def _testing(d):
    planned=set(_arr(d.get("planned_tests"),"planned_tests")); completed=set(_arr(d.get("completed_tests"),"completed_tests",0))
    return _result("test-evidence",{"planned_count":len(planned),"completed_count":len(completed),"coverage":round(len(planned&completed)/len(planned),4) if planned else 0,"missing":sorted(planned-completed)},"set intersection of declared planned and completed test identifiers",_refs(d))
def _hazard(d):
    signals=_arr(d.get("hazard_signals"),"hazard_signals")
    valid=[x for x in signals if isinstance(x,Mapping) and x.get("source_ref")]
    if not valid: raise EngineInputError("hazard signals require source_ref")
    return _result("hazard-risk-context",{"signal_count":len(valid),"escalation_required":True,"signals":[{"source_ref":x["source_ref"],"description":str(x.get("description",""))[:240]} for x in valid]},"evidence triage only",_refs(d),["Human safety authority must assess; this engine never determines safe operation"])
def _compat(d):
    required=d.get("required_configuration"); candidate=d.get("candidate_configuration")
    if not isinstance(required,Mapping) or not isinstance(candidate,Mapping): raise EngineInputError("configuration objects required")
    mismatches=sorted(k for k,v in required.items() if candidate.get(k)!=v)
    return _result("asset-compatibility",{"match":not mismatches,"mismatched_fields":mismatches},"exact match against supplied configuration constraints",_refs(d),["Compatibility is limited to fields supplied by the source owner"])
def _service(d):
    records=_arr(d.get("service_records"),"service_records",0)
    ordered=sorted((x for x in records if isinstance(x,Mapping) and isinstance(x.get("event_time"),str)),key=lambda x:x["event_time"])
    return _result("service-history",{"record_count":len(ordered),"latest_event":ordered[-1].get("event_time") if ordered else None,"source_refs":[x.get("source_ref") for x in ordered if x.get("source_ref")]},"chronological ordering of supplied service records",_refs(d))
def _recall(d):
    serial=d.get("serial_number"); affected=_arr(d.get("affected_serials"),"affected_serials",0)
    if not isinstance(serial,str) or not serial: raise EngineInputError("serial_number required")
    return _result("recall-applicability",{"exact_serial_match":serial in affected,"matched":serial in affected},"exact serial membership against supplied recall dataset",_refs(d),["Not a complete recall determination; verify jurisdiction, range and source currency"])
def _warranty(d):
    docs=_arr(d.get("required_documents"),"required_documents"); present=set(_arr(d.get("provided_documents"),"provided_documents",0))
    return _result("warranty-evidence",{"document_coverage":round(len(set(docs)&present)/len(set(docs)),4) if set(docs) else 1,"missing":sorted(set(docs)-present)},"required versus provided document coverage",_refs(d),["Does not decide warranty entitlement"])
def _insurance(d):
    required=set(_arr(d.get("required_evidence"),"required_evidence")); supplied=set(_arr(d.get("supplied_evidence"),"supplied_evidence",0))
    return _result("insurance-evidence",{"coverage":round(len(required&supplied)/len(required),4) if required else 1,"missing":sorted(required-supplied)},"evidence checklist coverage",_refs(d),["Does not assess coverage, liability or claim outcome"])
def _valuation(d):
    comps=_arr(d.get("comparable_values_minor"),"comparable_values_minor")
    vals=[_num(x,"comparable_values_minor") for x in comps]
    if any(x<0 for x in vals): raise EngineInputError("comparable values must be non-negative")
    return _result("asset-valuation",{"median_minor":_median(vals),"sample_count":len(vals)},"median of supplied comparable values",_refs(d),["No market data, currency conversion or appraisal adjustment is inferred"])
def _price(d):
    points=_arr(d.get("prices_minor"),"prices_minor")
    vals=[_num(x,"prices_minor") for x in points]
    if any(x<0 for x in vals): raise EngineInputError("prices must be non-negative")
    return _result("market-price-intelligence",{"median_minor":_median(vals),"minimum_minor":min(vals),"maximum_minor":max(vals)},"descriptive statistics over supplied prices",_refs(d),["Price freshness, market representativeness and currency must be reviewed"])
def _inventory(d):
    stock=_num(d.get("on_hand"),"on_hand"); demand=_num(d.get("expected_demand"),"expected_demand"); buffer=_num(d.get("safety_stock"),"safety_stock")
    if min(stock,demand,buffer)<0: raise EngineInputError("inventory quantities must be non-negative")
    return _result("inventory-intelligence",{"shortfall":max(0,demand+buffer-stock),"reorder_indicated":stock<demand+buffer},"stock compared with expected demand plus declared buffer",_refs(d))
def _procurement(d):
    need=set(_arr(d.get("required_capabilities"),"required_capabilities")); offers=_arr(d.get("offers"),"offers")
    ranked=[]
    for x in offers:
        if isinstance(x,Mapping) and isinstance(x.get("capabilities"),list):
            have=set(x["capabilities"]); ranked.append({"offer_ref":str(x.get("offer_ref",""))[:128],"coverage":len(need&have)/len(need),"missing":sorted(need-have)})
    return _result("procurement-matching",{"ranked_offers":sorted(ranked,key=lambda x:(-x["coverage"],x["offer_ref"]))},"capability set coverage ranking",_refs(d),["Commercial, quality and supplier due diligence are not inferred"])
def _charging(d):
    inp=_num(d.get("energy_input_kwh"),"energy_input_kwh"); out=_num(d.get("energy_output_kwh"),"energy_output_kwh")
    if inp<=0 or out<0 or out>inp*1.2: raise EngineInputError("energy values outside accepted bounds")
    return _result("charging-energy-performance",{"efficiency_percent":round(100*out/inp,3),"loss_kwh":round(inp-out,6)},"measured output divided by measured input",_refs(d),["Meter calibration, auxiliaries and operating conditions affect interpretation"])
def _secondlife(d):
    checks=_arr(d.get("assessment_checks"),"assessment_checks")
    passed=sum(1 for x in checks if isinstance(x,Mapping) and x.get("status")=="passed")
    return _result("second-life-assessment",{"checks_passed":passed,"checks_total":len(checks),"review_required":True},"count of explicitly passed supplied assessment checks",_refs(d),["Not a safety certification or permission to reuse; qualified testing and human approval required"])
def _circularity(d):
    routes=_arr(d.get("available_routes"),"available_routes")
    eligible=[x for x in routes if isinstance(x,Mapping) and x.get("authorised") is True and x.get("evidence_ref")]
    return _result("circularity-pathway",{"eligible_declared_routes":[{"route_id":x.get("route_id"),"evidence_ref":x["evidence_ref"]} for x in eligible]},"filter of explicitly authorised routes with evidence reference",_refs(d))
def _materials(d):
    total=_num(d.get("input_mass_kg"),"input_mass_kg"); recovered=_num(d.get("recovered_mass_kg"),"recovered_mass_kg")
    if total<=0 or recovered<0 or recovered>total: raise EngineInputError("mass balance outside accepted bounds")
    return _result("materials-recovery",{"recovery_rate_percent":round(100*recovered/total,3),"unrecovered_mass_kg":round(total-recovered,6)},"recovered mass divided by declared input mass",_refs(d),["Material composition and measurement method require source verification"])
def _carbon(d):
    activity=_num(d.get("activity_units"),"activity_units"); factor=_num(d.get("emission_factor"),"emission_factor")
    if activity<0 or factor<0: raise EngineInputError("activity and emission factor must be non-negative")
    return _result("carbon-sustainability",{"estimated_emissions":round(activity*factor,6),"unit":str(d.get("result_unit","factor_unit"))[:32]},"activity data multiplied by supplied emission factor",_refs(d),["Factor boundary, vintage and assurance status must be disclosed"])
def _eol(d):
    steps=_arr(d.get("logistics_steps"),"logistics_steps",0)
    pending=[str(x.get("step_id")) for x in steps if isinstance(x,Mapping) and x.get("status")!="completed"]
    return _result("end-of-life-logistics",{"steps_total":len(steps),"pending_step_ids":pending,"workflow_complete":not pending},"workflow completeness over supplied logistics steps",_refs(d))
def _configuration(d):
    expected=d.get("expected"); observed=d.get("observed")
    if not isinstance(expected,Mapping) or not isinstance(observed,Mapping): raise EngineInputError("expected and observed configuration required")
    return _result("asset-configuration",{"changed_fields":sorted(k for k in set(expected)|set(observed) if expected.get(k)!=observed.get(k))},"field-by-field comparison of declared configurations",_refs(d))
def _flow(d):
    counts=_arr(d.get("interval_counts"),"interval_counts")
    vals=[_num(x,"interval_counts") for x in counts]
    if any(x<0 for x in vals): raise EngineInputError("flow counts must be non-negative")
    slope,mean=_trend(vals) if len(vals)>1 else (0.0,vals[0])
    return _result("mobility-flow",{"mean_per_interval":round(mean,4),"trend_per_interval":round(slope,4),"total":sum(vals)},"descriptive count and linear trend",_refs(d),["No traffic-control action or public-safety conclusion is generated"])
def _maintenance(d):
    due=_arr(d.get("maintenance_due"),"maintenance_due",0)
    overdue=[x for x in due if isinstance(x,Mapping) and x.get("status")=="overdue"]
    return _result("maintenance-planning",{"overdue_count":len(overdue),"overdue_refs":[str(x.get("work_ref",""))[:128] for x in overdue]},"count of records explicitly marked overdue by source system",_refs(d),["Does not authorise work or override OEM/operator maintenance procedures"])
def _incident(d):
    items=_arr(d.get("incident_items"),"incident_items")
    refs=[str(x.get("evidence_ref")) for x in items if isinstance(x,Mapping) and x.get("evidence_ref")]
    return _result("incident-evidence-triage",{"item_count":len(items),"evidence_linked_count":len(refs),"unlinked_count":len(items)-len(refs)},"evidence-linkage completeness",_refs(d),["Human incident commander or competent authority retains all decisions"])
def _compliance(d):
    req=_arr(d.get("requirements"),"requirements"); evidence=d.get("evidence_by_requirement",{})
    if not isinstance(evidence,Mapping): raise EngineInputError("evidence_by_requirement must be an object")
    mapped=[r for r in req if isinstance(r,str) and isinstance(evidence.get(r),list) and len(evidence[r])>0]
    return _result("compliance-mapping",{"mapped_count":len(mapped),"requirement_count":len(req),"unmapped":[r for r in req if r not in mapped]},"presence mapping between declared requirements and evidence references",_refs(d),["No legal compliance opinion or certification is produced"])
def _trust(d):
    digest=d.get("content_sha256"); content=d.get("content")
    if not isinstance(content,str) or not isinstance(digest,str): raise EngineInputError("content and content_sha256 required")
    actual=hashlib.sha256(content.encode("utf-8")).hexdigest()
    return _result("trust-verification",{"integrity_match":hmac_compare(actual,digest),"computed_sha256":actual},"SHA-256 integrity comparison",_refs(d),["Integrity match does not prove source authenticity, signer identity or truth"])
def hmac_compare(a,b):
    import hmac
    return hmac.compare_digest(a,b)

_ALGORITHMS={
"asset-identity-provenance":_identity,"battery-health-estimation":_battery_health,"battery-diagnostics":_diagnostics,
"predictive-failure":_failure,"thermal-context-risk":_thermal,"battery-degradation":_degradation,
"remaining-useful-life":_rul,"test-evidence":_testing,"hazard-risk-context":_hazard,
"asset-compatibility":_compat,"service-history":_service,"recall-applicability":_recall,
"warranty-evidence":_warranty,"insurance-evidence":_insurance,"asset-valuation":_valuation,
"market-price-intelligence":_price,"inventory-intelligence":_inventory,"procurement-matching":_procurement,
"charging-energy-performance":_charging,"second-life-assessment":_secondlife,"circularity-pathway":_circularity,
"materials-recovery":_materials,"carbon-sustainability":_carbon,"end-of-life-logistics":_eol,
"asset-configuration":_configuration,"mobility-flow":_flow,"maintenance-planning":_maintenance,
"incident-evidence-triage":_incident,"compliance-mapping":_compliance,"trust-verification":_trust}
def run_engine(engine_id:str,inputs:Mapping[str,Any])->dict[str,Any]:
    if not isinstance(engine_id,str) or not engine_id.startswith("axis.engine."): raise EngineInputError("unknown engine ID")
    key=engine_id.removeprefix("axis.engine.")
    fn=_ALGORITHMS.get(key)
    if fn is None: raise EngineInputError("engine algorithm not implemented")
    if not isinstance(inputs,Mapping): raise EngineInputError("inputs must be an object")
    return fn(inputs)
def implemented_engine_ids(): return tuple("axis.engine."+k for k in sorted(_ALGORITHMS))
