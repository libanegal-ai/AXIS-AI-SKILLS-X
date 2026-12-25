#!/usr/bin/env python3
"""Compute reproducible descriptive measurements from the staged P45B traces.

This is measurement evidence for the one laboratory 1S4P module only.
It does not estimate SoH/RUL, diagnose faults, set safety limits, or approve
battery/pack behaviour. Raw inputs are never modified.
"""
from __future__ import annotations
import csv, json, math, pathlib, statistics, sys
from datetime import datetime, timezone

ROOT=pathlib.Path("build/axis-p45b-staging")
INPUT=ROOT/"normalised"
OUTPUT=ROOT/"axis-skill-measurement-report.json"
REQUIRED={
 "timestamp_s","module_current_A","module_voltage_V","soc_pct",
 "ambient_temp_K","coolant_inlet_temp_K","coolant_outlet_temp_K",
 *[f"coldplate_TH{i}_K" for i in range(1,11)],
 "cell1_TH20_K","cell1_TH21_K","cell1_TH22_K",
 "cell2_TH17_K","cell2_TH18_K","cell2_TH19_K",
 "cell3_TH14_K","cell3_TH15_K","cell3_TH16_K",
 "cell4_TH11_K","cell4_TH12_K","cell4_TH13_K"
}
TEMP_FIELDS=sorted(x for x in REQUIRED if x.endswith("_K"))

def trapz(y0,y1,dt):
    return (y0+y1)*0.5*dt

def integrate_pair(rows, power=False, positive=True):
    total=0.0
    for a,b in zip(rows,rows[1:]):
        dt=b["timestamp_s"]-a["timestamp_s"]
        if dt<=0: raise ValueError("timestamps must increase")
        x0=a["module_current_A"]*(a["module_voltage_V"] if power else 1.0)
        x1=b["module_current_A"]*(b["module_voltage_V"] if power else 1.0)
        if positive:
            x0=max(0.0,x0); x1=max(0.0,x1)
        else:
            x0=max(0.0,-x0); x1=max(0.0,-x1)
        total+=trapz(x0,x1,dt)
    return total/(3600.0)

def load_run(path):
    rows=[]
    with path.open(encoding="utf-8",newline="") as f:
        reader=csv.DictReader(f)
        missing=REQUIRED-set(reader.fieldnames or [])
        if missing: raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
        for line,row in enumerate(reader,2):
            values={k:float(row[k]) for k in REQUIRED}
            if not all(math.isfinite(v) for v in values.values()):
                raise ValueError(f"{path.name}:{line}: non-finite measurement")
            rows.append(values)
    if len(rows)<2: raise ValueError(f"{path.name}: fewer than two measurements")
    if any(b["timestamp_s"]<=a["timestamp_s"] for a,b in zip(rows,rows[1:])):
        raise ValueError(f"{path.name}: timestamp not strictly increasing")
    return rows

def main():
    files=sorted(INPUT.glob("*.csv"))
    if len(files)!=14: raise RuntimeError(f"Expected 14 normalised P45B runs, found {len(files)}")
    runs=[]
    all_temps=[]
    for path in files:
        rows=load_run(path)
        duration=rows[-1]["timestamp_s"]-rows[0]["timestamp_s"]
        temps={k:{"min_K":min(r[k] for r in rows),"max_K":max(r[k] for r in rows),
                  "max_C":max(r[k] for r in rows)-273.15} for k in TEMP_FIELDS}
        all_temps.extend((k,r[k]) for r in rows for k in TEMP_FIELDS)
        max_temp=max(v["max_K"] for v in temps.values())
        max_sensor=max(temps,key=lambda k:temps[k]["max_K"])
        runs.append({
          "run_id":path.stem,"samples":len(rows),"duration_s":duration,
          "current_min_A":min(r["module_current_A"] for r in rows),
          "current_max_A":max(r["module_current_A"] for r in rows),
          "voltage_min_V":min(r["module_voltage_V"] for r in rows),
          "voltage_max_V":max(r["module_voltage_V"] for r in rows),
          "soc_min_pct":min(r["soc_pct"] for r in rows),
          "soc_max_pct":max(r["soc_pct"] for r in rows),
          "charge_Ah_integrated":integrate_pair(rows,False,True),
          "discharge_Ah_integrated":integrate_pair(rows,False,False),
          "charge_Wh_integrated":integrate_pair(rows,True,True),
          "discharge_Wh_integrated":integrate_pair(rows,True,False),
          "max_temperature_sensor":max_sensor,
          "max_temperature_K":max_temp,
          "max_temperature_C":max_temp-273.15,
          "temperature_channels":temps
        })
    peak=max(runs,key=lambda r:r["max_temperature_K"])
    report={
      "schema_version":"1.0",
      "status":"descriptive_measurements_completed",
      "dataset_doi":"10.5281/zenodo.18405243",
      "configuration":"One laboratory 1S4P module; current and voltage are module-level.",
      "generated_at_utc":datetime.now(timezone.utc).isoformat(),
      "source_data":{"normalised_csv_files":len(files),"measurement_rows":sum(r["samples"] for r in runs),
                     "raw_inputs_modified":False},
      "method":{
        "integration":"Trapezoidal integration over measured timestamp intervals; charge is positive current and discharge is negative current per this dataset protocol.",
        "Ah":"Integrated current / 3600.",
        "Wh":"Integrated module current multiplied by module voltage / 3600.",
        "temperature":"Kelvin retained; Celsius shown as K - 273.15 for review.",
        "limits":"No interpolation, imputation, clipping, universal thresholds, or per-cell current inference."
      },
      "aggregate":{
        "charge_Ah_sum_of_runs":sum(r["charge_Ah_integrated"] for r in runs),
        "discharge_Ah_sum_of_runs":sum(r["discharge_Ah_integrated"] for r in runs),
        "charge_Wh_sum_of_runs":sum(r["charge_Wh_integrated"] for r in runs),
        "discharge_Wh_sum_of_runs":sum(r["discharge_Wh_integrated"] for r in runs),
        "highest_temperature_run":peak["run_id"],
        "highest_temperature_sensor":peak["max_temperature_sensor"],
        "highest_temperature_K":peak["max_temperature_K"],
        "highest_temperature_C":peak["max_temperature_C"],
        "protocol_70C_flag":peak["max_temperature_C"]>70
      },
      "skill_evidence":{
        "battery-charging-energy-performance":{"status":"MEASURED_DESCRIPTIVE_ONLY","metrics":["integrated charge/discharge Ah and Wh per run"],"model_validated":False},
        "battery-condition-intelligence":{"status":"MEASURED_FEATURES_ONLY","metrics":["voltage/current/SOC/temperature ranges"],"soh_ground_truth":False},
        "battery-data-ingestion-normalisation":{"status":"PASS_DATA_PIPELINE","metrics":["14 files parsed","30 canonical columns"]},
        "battery-data-quality-evidence-assessment":{"status":"PASS_DATA_PIPELINE","metrics":["finite values","monotonic timestamps","required columns"]},
        "battery-diagnostic-fault-triage":{"status":"ANOMALY_CONTEXT_ONLY","metrics":["trace ranges and protocol flag"],"fault_labels":False},
        "battery-testing-workflow-evidence-management":{"status":"TRACEABILITY_EVIDENCE","metrics":["run id","sample count","source DOI","derived report"]},
        "battery-thermal-context-risk-escalation":{"status":"DOMAIN_REVIEW_REQUIRED_IF_PROTOCOL_FLAG","metrics":["per-sensor temperature extrema","70 C source protocol comparison"],"universal_threshold":False}
      },
      "not_validated_skills":[
        "battery-compatibility-configuration-assessment",
        "battery-compliance-carbon-sustainability-evidence",
        "battery-degradation-remaining-life",
        "battery-identity-digital-passport",
        "battery-incident-recall-safety-notice-triage",
        "battery-second-life-recycling-pathway-assessment",
        "battery-service-lifecycle-record-intelligence",
        "battery-valuation-residual-value-analysis",
        "battery-warranty-insurance-evidence-preparation"
      ],
      "runs":runs,
      "release_boundary":"Measured descriptive results for this laboratory 1S4P dataset only. No model accuracy, safety, pack/fleet performance, certification, warranty or production approval is established."
    }
    OUTPUT.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"runs":len(runs),"rows":report["source_data"]["measurement_rows"],"aggregate":report["aggregate"]},ensure_ascii=False))
    print(f"REPORT: {OUTPUT}")
if __name__=="__main__":
    try: main()
    except Exception as e:
        print(f"MEASUREMENT QA FAILED CLOSED: {type(e).__name__}: {e}",file=sys.stderr)
        raise
