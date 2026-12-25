#!/usr/bin/env python3
"""Download, verify and normalise the licensed P45B 1s4p dataset for AXIS staging.

Raw Zenodo archive is retained unchanged in the CI artifact. CSV values are
copied to canonical CSV files with source units preserved. No model training,
safety classification or production decision is performed.
"""
from __future__ import annotations
import csv, hashlib, io, json, math, os, re, sys, urllib.request, zipfile
from datetime import datetime, timezone
from pathlib import Path

RECORD_ID = "18405243"
EXPECTED_FILE = "1s4p Battery Module Measurement.zip"
LICENSES = {"cc-by-4.0", "CC-BY-4.0", "CC BY 4.0"}
API = f"https://zenodo.org/api/records/{RECORD_ID}"
OUT = Path(os.environ.get("AXIS_DATA_DIR", "build/axis-p45b-staging"))
MAX_MEMBER_BYTES = 512 * 1024 * 1024
SOURCE_HEADER = [
 "timesamp","current","voltage","SOC","liquid_flow","temp_ambient","temp_inlet","temp_outlet",
 "temp_TH1","temp_TH2","temp_TH3","temp_TH4","temp_TH5","temp_TH6","temp_TH7","temp_TH8","temp_TH9","temp_TH10",
 "temp_cell-1_TH20","temp_cell-1_TH21","temp_cell-1_TH22",
 "temp_cell-2_TH17","temp_cell-2_TH18","temp_cell-2_TH19",
 "temp_cell-3_TH14","temp_cell-3_TH15","temp_cell-3_TH16",
 "temp_cell-4_TH11","temp_cell-4_TH12","temp_cell-4_TH13"
]
CANONICAL_HEADER = [
 "timestamp_s","module_current_A","module_voltage_V","soc_pct","coolant_flow_L_min",
 "ambient_temp_K","coolant_inlet_temp_K","coolant_outlet_temp_K",
 *[f"coldplate_TH{i}_K" for i in range(1,11)],
 "cell1_TH20_K","cell1_TH21_K","cell1_TH22_K",
 "cell2_TH17_K","cell2_TH18_K","cell2_TH19_K",
 "cell3_TH14_K","cell3_TH15_K","cell3_TH16_K",
 "cell4_TH11_K","cell4_TH12_K","cell4_TH13_K"
]
EXPECTED_UNITS = ["s","A","V","%","L/min"] + ["K"]*25

def request_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"AXIS-Battery-Data-QA/1.0"})
    with urllib.request.urlopen(req,timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))

def download(url,target):
    req=urllib.request.Request(url,headers={"User-Agent":"AXIS-Battery-Data-QA/1.0"})
    h256,hmd5,total=hashlib.sha256(),hashlib.md5(),0
    with urllib.request.urlopen(req,timeout=120) as r,target.open("wb") as out:
        while True:
            block=r.read(1024*1024)
            if not block: break
            out.write(block); h256.update(block); hmd5.update(block); total+=len(block)
    return total,h256.hexdigest(),hmd5.hexdigest()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    meta=request_json(API)
    md=meta.get("metadata",{})
    lic=md.get("license") or {}
    if isinstance(lic,list):
        lic_id=next((x.get("id") for x in lic if isinstance(x,dict) and x.get("id")),None)
    elif isinstance(lic,dict):
        lic_id=lic.get("id")
    else:
        lic_id=str(lic)
    if lic_id not in LICENSES:
        raise RuntimeError(f"BLOCKED: unexpected licence {lic_id!r}")
    files_field=meta.get("files",[])
    if isinstance(files_field,dict):
        entries=files_field.get("entries",[])
    elif isinstance(files_field,list):
        entries=files_field
    else:
        entries=[]
    matches=[x for x in entries if x.get("key")==EXPECTED_FILE]
    if len(matches)!=1:
        raise RuntimeError(f"BLOCKED: expected exactly one {EXPECTED_FILE!r}; found {len(matches)}")
    item=matches[0]
    if not (1_000_000 <= item.get("size",0) <= 100_000_000):
        raise RuntimeError(f"BLOCKED: source size outside safe bounds: {item.get('size')}")
    archive=OUT/EXPECTED_FILE
    size,sha256,md5=download(item["links"]["self"],archive)
    if size!=item["size"]:
        archive.unlink(missing_ok=True)
        raise RuntimeError(f"SIZE MISMATCH: expected {item['size']}, got {size}")
    source_md5=(item.get("checksum") or "").split(":")[-1].lower()
    if source_md5 and md5.lower()!=source_md5:
        archive.unlink(missing_ok=True)
        raise RuntimeError(f"MD5 MISMATCH: expected {source_md5}, got {md5}")

    inventory=[]
    normalised_dir=OUT/"normalised"
    normalised_dir.mkdir(exist_ok=True)
    run_summaries=[]
    total_rows=0
    csv_count=0
    with zipfile.ZipFile(archive) as zf:
        bad=zf.testzip()
        if bad: raise RuntimeError(f"ZIP CRC FAILURE: {bad}")
        for info in zf.infolist():
            name=info.filename
            member_path=Path(name)
            if member_path.is_absolute() or ".." in member_path.parts:
                raise RuntimeError(f"UNSAFE ZIP MEMBER PATH: {name}")
            if info.file_size>MAX_MEMBER_BYTES:
                raise RuntimeError(f"ZIP MEMBER TOO LARGE FOR AUTOMATED INSPECTION: {name}")
            row={"name":name,"bytes":info.file_size,"is_dir":info.is_dir()}
            if not info.is_dir() and name.lower().endswith(".csv") and "/AllData/" in name:
                csv_count+=1
                run_id=Path(name).stem.replace("FreeTwinEV_1s4p_","")
                with zf.open(info) as raw:
                    text=io.TextIOWrapper(raw,encoding="utf-8-sig",newline="")
                    reader=csv.reader(text)
                    header=next(reader,None)
                    units=next(reader,None)
                    if header!=SOURCE_HEADER:
                        raise RuntimeError(f"HEADER MISMATCH in {name}: {header}")
                    if units!=EXPECTED_UNITS:
                        raise RuntimeError(f"UNIT ROW MISMATCH in {name}: {units}")
                    target=normalised_dir/f"{run_id}.csv"
                    row_count=0
                    previous_ts=None
                    minima=[math.inf]*len(CANONICAL_HEADER)
                    maxima=[-math.inf]*len(CANONICAL_HEADER)
                    with target.open("w",encoding="utf-8",newline="") as out:
                        writer=csv.writer(out)
                        writer.writerow(CANONICAL_HEADER)
                        for source_row in reader:
                            if len(source_row)!=len(SOURCE_HEADER):
                                raise RuntimeError(f"FIELD COUNT MISMATCH in {name}, row {row_count+3}")
                            try:
                                values=[float(v) for v in source_row]
                            except ValueError as exc:
                                raise RuntimeError(f"NON-NUMERIC VALUE in {name}, row {row_count+3}") from exc
                            if not all(math.isfinite(v) for v in values):
                                raise RuntimeError(f"NON-FINITE VALUE in {name}, row {row_count+3}")
                            ts=values[0]
                            if previous_ts is not None and ts<=previous_ts:
                                raise RuntimeError(f"NON-MONOTONIC TIMESTAMP in {name}, row {row_count+3}")
                            previous_ts=ts
                            if not 0 <= values[3] <= 100:
                                raise RuntimeError(f"SOC OUT OF RANGE in {name}, row {row_count+3}")
                            if values[2] <= 0 or any(v<=0 for v in values[5:]):
                                raise RuntimeError(f"NON-POSITIVE VOLTAGE/TEMPERATURE in {name}, row {row_count+3}")
                            for i,v in enumerate(values):
                                minima[i]=min(minima[i],v); maxima[i]=max(maxima[i],v)
                            writer.writerow(source_row)
                            row_count+=1
                if row_count==0:
                    raise RuntimeError(f"EMPTY MEASUREMENT CSV: {name}")
                total_rows+=row_count
                run_summaries.append({
                  "run_id":run_id,"source_csv":name,"normalised_csv":f"normalised/{run_id}.csv",
                  "rows":row_count,"columns":len(CANONICAL_HEADER),
                  "timestamp_start_s":minima[0],"timestamp_end_s":maxima[0],
                  "module_current_min_A":minima[1],"module_current_max_A":maxima[1],
                  "module_voltage_min_V":minima[2],"module_voltage_max_V":maxima[2],
                  "soc_min_pct":minima[3],"soc_max_pct":maxima[3],
                  "temperature_min_K":min(minima[5:]),"temperature_max_K":max(maxima[5:])
                })
                row["normalisation"]="header renamed to canonical schema; original numeric tokens and units preserved"
            inventory.append(row)
    if csv_count!=14 or len(run_summaries)!=14:
        raise RuntimeError(f"EXPECTED 14 measurement CSVs, found {csv_count}")
    if total_rows!=22247:
        raise RuntimeError(f"EXPECTED 22,247 measurement rows, found {total_rows}")
    result={
      "dataset":"P45B 1s4p Battery Module Measurement",
      "record_id":RECORD_ID,"doi":"10.5281/zenodo.18405243",
      "authors":["Milan Plzák","Šimon Berta","Andrej Ürge","Martin Baťa"],
      "license":lic_id,"license_url":"https://creativecommons.org/licenses/by/4.0/",
      "retrieved_at_utc":datetime.now(timezone.utc).isoformat(),
      "source_file":EXPECTED_FILE,"bytes":size,"source_md5":md5,"sha256":sha256,
      "zip_crc":"passed","archive_members":inventory,
      "measurement_csv_count":csv_count,"measurement_runs":run_summaries,
      "total_measurement_rows":total_rows,"canonical_schema":CANONICAL_HEADER,
      "unit_policy":"Original source units preserved: seconds, amperes, volts, percent, L/min and Kelvin.",
      "current_sign_policy":"Use the experiment protocol: negative current is discharge and positive current is charge; retain signed source values.",
      "scope":"One laboratory 1S4P module of four Molicel INR21700-P45B cells in parallel; current and voltage are module-level; temperature channels are sensor-specific.",
      "processing":"Raw archive retained unchanged. CSV measurement data copied to canonical schema; source numeric tokens and units preserved. No filtering or imputation.",
      "models_trained":False,"production_approved":False
    }
    (OUT/"provenance-and-schema-report.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    attribution=(
      "Data: Plzák, M., Berta, Š., Ürge, A., & Baťa, M. (2026), "
      "P45B 1s4p Battery Module Measurement, Zenodo, DOI:10.5281/zenodo.18405243. "
      "Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). "
      "AXIS changes: CSV headers mapped to canonical names; source values and units preserved."
    )
    (OUT/"ATTRIBUTION.txt").write_text(attribution+"\n",encoding="utf-8")
    print(json.dumps({"license":lic_id,"bytes":size,"md5":md5,"sha256":sha256,"csv_runs":csv_count,"measurement_rows":total_rows,"normalised_files":csv_count},ensure_ascii=False))
    print("PASS: licence, download size, MD5, SHA-256, ZIP CRC, 14 CSV schemas, units, numeric fields, timestamps and SOC range.")
    print("LIMIT: laboratory dataset QA only; no model training, safety validation or production approval.")

if __name__=="__main__":
    try: main()
    except Exception as exc:
        import traceback
        print(f"FAILED CLOSED: {type(exc).__name__}: {exc}",file=sys.stderr)
        traceback.print_exc()
        raise SystemExit(1)
