"""Canonical AXIS AI Engine inventory linked to 30 tested baseline routines.

The routines are deterministic, evidence-bounded and informational only.
They remain proposed pending domain validation and production approval.
"""
from __future__ import annotations
from dataclasses import dataclass

DOMAINS=frozenset({"road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility","cross_domain"})
OUTPUT_CLASSES=frozenset({"INFORMATIONAL","ESTIMATED","PREDICTIVE","RECOMMENDATION","VERIFIED","HUMAN_APPROVED","BLOCKED"})

@dataclass(frozen=True)
class EngineDefinition:
    engine_id:str
    name:str
    purpose:str
    domains:tuple[str,...]
    output_classes:tuple[str,...]
    execution_mode:str="read_only"
    lifecycle_status:str="proposed"
    implementation_status:str="baseline_implemented"
    human_review_required:bool=True

_ROWS=(
("asset-identity-provenance","Asset Identity & Provenance","Resolve asset identity and preserve source provenance",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","ESTIMATED")),
("battery-health-estimation","Battery Health Estimation","Estimate chemistry- and application-specific battery condition",("road_automotive","heavy_equipment","micromobility","cross_domain"),("ESTIMATED","PREDICTIVE","RECOMMENDATION")),
("battery-diagnostics","Battery Diagnostics","Structure diagnostic evidence and candidate fault context",("road_automotive","heavy_equipment","micromobility","cross_domain"),("INFORMATIONAL","ESTIMATED","RECOMMENDATION")),
("predictive-failure","Predictive Failure Intelligence","Identify evidence-backed failure indicators and uncertainty",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("PREDICTIVE","RECOMMENDATION")),
("thermal-context-risk","Thermal Context & Risk","Assess contextual thermal evidence without universal thresholds",("road_automotive","heavy_equipment","micromobility","cross_domain"),("INFORMATIONAL","ESTIMATED","PREDICTIVE","BLOCKED")),
("battery-degradation","Battery Degradation Forecast","Estimate degradation trends for a declared battery configuration",("road_automotive","heavy_equipment","micromobility","cross_domain"),("ESTIMATED","PREDICTIVE")),
("remaining-useful-life","Remaining Useful Life","Estimate remaining useful life with confidence and data-quality limits",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("ESTIMATED","PREDICTIVE")),
("test-evidence","Testing & Benchmark Evidence","Organise test plans, results and traceable evidence",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility","cross_domain"),("INFORMATIONAL","RECOMMENDATION","HUMAN_APPROVED")),
("hazard-risk-context","Hazard Risk Context","Triage hazards from authorised evidence and route for human review",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility","cross_domain"),("INFORMATIONAL","ESTIMATED","BLOCKED")),
("asset-compatibility","Asset Compatibility","Compare declared asset configuration against versioned compatibility evidence",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","ESTIMATED","RECOMMENDATION")),
("service-history","Service History Intelligence","Link authorised service and maintenance records with provenance",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","ESTIMATED")),
("recall-applicability","Recall Applicability","Prepare evidence-based recall applicability triage for human review",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","ESTIMATED","RECOMMENDATION","HUMAN_APPROVED")),
("warranty-evidence","Warranty Evidence","Assemble warranty evidence without deciding entitlement",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","RECOMMENDATION","HUMAN_APPROVED")),
("insurance-evidence","Insurance Evidence","Structure asset and incident evidence for authorised insurance workflows",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","RECOMMENDATION","HUMAN_APPROVED")),
("asset-valuation","Asset Valuation & Residual Value","Estimate value context from declared comparable evidence",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("ESTIMATED","PREDICTIVE","RECOMMENDATION")),
("market-price-intelligence","Market Price Intelligence","Summarise authorised market price evidence and its freshness",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","ESTIMATED")),
("inventory-intelligence","Inventory Intelligence","Assess inventory availability and data quality from authorised sources",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","ESTIMATED")),
("procurement-matching","Procurement Matching","Match declared procurement requirements with authorised catalogue evidence",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","RECOMMENDATION")),
("charging-energy-performance","Charging & Energy Performance","Analyse charging sessions and energy performance in declared contexts",("road_automotive","heavy_equipment","micromobility","cross_domain"),("INFORMATIONAL","ESTIMATED","PREDICTIVE")),
("second-life-assessment","Second-Life Assessment","Assess evidence for potential second-life pathways; no safety certification",("road_automotive","heavy_equipment","cross_domain"),("ESTIMATED","RECOMMENDATION","HUMAN_APPROVED")),
("circularity-pathway","Circularity Pathway Intelligence","Map evidence-supported reuse, repair and recycling pathways",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility","cross_domain"),("INFORMATIONAL","RECOMMENDATION")),
("materials-recovery","Materials Recovery Intelligence","Structure declared material composition and recovery evidence",("road_automotive","heavy_equipment","cross_domain"),("INFORMATIONAL","ESTIMATED")),
("carbon-sustainability","Carbon & Sustainability Evidence","Calculate bounded sustainability indicators from declared factors and sources",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility","cross_domain"),("ESTIMATED","RECOMMENDATION")),
("end-of-life-logistics","End-of-Life Logistics","Coordinate evidence and logistics status for authorised end-of-life workflows",("road_automotive","heavy_equipment","cross_domain"),("INFORMATIONAL","RECOMMENDATION","HUMAN_APPROVED")),
("asset-configuration","Asset Configuration Intelligence","Compare asset configuration records and flag inconsistencies",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","ESTIMATED")),
("mobility-flow","Mobility Flow Intelligence","Analyse authorised traffic, transit and mobility-flow observations",("road_automotive","public_transport","micromobility"),("INFORMATIONAL","ESTIMATED","PREDICTIVE")),
("maintenance-planning","Maintenance Planning Intelligence","Prepare maintenance planning context from authorised condition and work records",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility"),("INFORMATIONAL","PREDICTIVE","RECOMMENDATION")),
("incident-evidence-triage","Incident & Evidence Triage","Organise incident evidence and uncertainty for accountable review",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility","cross_domain"),("INFORMATIONAL","ESTIMATED","RECOMMENDATION","BLOCKED")),
("compliance-mapping","Compliance Mapping Intelligence","Map declared requirements to evidence without asserting legal compliance",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility","cross_domain"),("INFORMATIONAL","ESTIMATED","RECOMMENDATION","HUMAN_APPROVED")),
("trust-verification","Trust & Evidence Verification","Check integrity, provenance and verification method metadata",("road_automotive","aviation","maritime","railway","heavy_equipment","public_transport","micromobility","cross_domain"),("INFORMATIONAL","VERIFIED","BLOCKED")),
)

ENGINES=tuple(EngineDefinition("axis.engine."+r[0],r[1],r[2],r[3],r[4]) for r in _ROWS)

def validate_catalogue():
    ids=[e.engine_id for e in ENGINES]
    if len(ENGINES)!=30 or len(ids)!=len(set(ids)):raise ValueError("engine catalogue must contain 30 unique IDs")
    for e in ENGINES:
        if not e.domains or not set(e.domains)<=DOMAINS:raise ValueError("invalid engine domain: "+e.engine_id)
        if not e.output_classes or not set(e.output_classes)<=OUTPUT_CLASSES:raise ValueError("invalid output class: "+e.engine_id)
        if e.execution_mode!="read_only" or e.lifecycle_status!="proposed" or e.implementation_status!="baseline_implemented":
            raise ValueError("baseline engine must remain read-only and proposed pending domain validation")
    return True

def list_engines(*,domain=None):
    validate_catalogue()
    if domain is not None and domain not in DOMAINS:raise ValueError("unsupported mobility domain")
    return tuple(e for e in ENGINES if domain is None or domain in e.domains)
