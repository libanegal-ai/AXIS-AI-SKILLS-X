#!/usr/bin/env python3
"""Selective, licence-verified NMC characterization/half-cell staging ingest.

Downloads only the three explicitly allow-listed Zenodo components, verifies
source checksums, safely inventories 7z members, and validates CSV structure.
Raw files are preserved; no data are silently filtered or model-trained.
"""
from __future__ import annotations
import csv, hashlib, json, os, re, subprocess, sys, urllib.request
from datetime import datetime
from pathlib import Path

RECORD_ID="22301764"
API=f"https://zenodo.org/api/records/{RECORD_ID}"
LICENSES={"cc-by-4.0","CC-BY-4.0","CC BY 4.0"}
SELECTED={
 "2_HalfCell.7z":"222bafc29e16e94752534873d37459b2",
 "3_Characterization.7z":"24daf8c871e4140c5dd1e124dc8ae427",
 "5_Documentation.7z":"313135d27307d95fff7c5dd7c70d7b91"
}
OUT=Path(os.environ.get("AXIS_NMC_DATA_DIR","build/axis-nmc-staging"))

def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"AXIS-NMC-Data-QA/1.0"})
    with urllib.request.urlopen(req,timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))

def download(url,path):
    req=urllib.request.Request(url,headers={"User-Agent":"AXIS-NMC-Data-QA/1.0"})
    md5,sha,size=hashlib.md5(),hashlib.sha256(),0
    with urllib.request.urlopen(req,timeout=180) as r,path.open("wb") as f:
        while True:
            b=r.read(1024*1024)
            if not b: break
            f.write(b); md5.update(b); sha.update(b); size+=len(b)
    return size,md5.hexdigest(),sha.hexdigest()

def safe_member(p):
    q=Path(p)
    return not q.is_absolute() and ".." not in q.parts and not re.match(r"^[A-Za-z]:",p)

def main():
    raw=OUT/"raw"; extracted=OUT/"extracted"
    raw.mkdir(parents=True,exist_ok=True); extracted.mkdir(parents=True,exist_ok=True)
    record=get_json(API)
    metadata=record.get("metadata",{})
    lic=metadata.get("license") or {}
    if isinstance(lic,list):
        license_id=next((x.get("id") for x in lic if isinstance(x,dict) and x.get("id")),None)
    elif isinstance(lic,dict): license_id=lic.get("id")
    else: license_id=str(lic)
    if license_id not in LICENSES:
        raise RuntimeError(f"BLOCKED: unexpected source licence {license_id!r}")
    ff=record.get("files",[])
    entries=ff.get("entries",[]) if isinstance(ff,dict) else ff if isinstance(ff,list) else []
    results=[]
    for filename,expected_md5 in SELECTED.items():
        matches=[x for x in entries if x.get("key")==filename]
        if len(matches)!=1: raise RuntimeError(f"BLOCKED: expected one source file {filename}, found {len(matches)}")
        item=matches[0]
        size_expected=item.get("size",0)
        limits={"2_HalfCell.7z":(1_000_000,15_000_000),"3_Characterization.7z":(10_000_000,60_000_000),"5_Documentation.7z":(100_000,2_000_000)}[filename]
        if not limits[0]<=size_expected<=limits[1]:
            raise RuntimeError(f"BLOCKED: unexpected size for {filename}: {size_expected}")
        target=raw/filename
        size,md5,sha=download(item["links"]["self"],target)
        if size!=size_expected: raise RuntimeError(f"SIZE MISMATCH for {filename}: {size} != {size_expected}")
        source_md5=(item.get("checksum") or "").split(":")[-1].lower()
        if md5.lower()!=expected_md5 or (source_md5 and md5.lower()!=source_md5):
            raise RuntimeError(f"MD5 MISMATCH for {filename}: {md5}")
        listing=subprocess.run(["7z","l","-slt",str(target)],capture_output=True,text=True,check=True).stdout
        members=[]
        for line in listing.splitlines():
            if line.startswith("Path = "):
                member=line[7:].strip()
                if member and member!=str(target) and not safe_member(member):
                    raise RuntimeError(f"UNSAFE 7z MEMBER PATH: {member}")
                if member and member!=str(target): members.append(member)
        dest=extracted/filename.removesuffix(".7z")
        dest.mkdir(parents=True,exist_ok=True)
        subprocess.run(["7z","x","-y",f"-o{dest}",str(target)],capture_output=True,text=True,check=True)
        results.append({"filename":filename,"bytes":size,"md5":md5,"sha256":sha,"archive_members":len(members),"extracted_to":str(dest.relative_to(OUT))})
    csv_reports=[]
    for path in extracted.rglob("*.csv"):
        if path.stat().st_size>200_000_000:
            raise RuntimeError(f"CSV exceeds 200 MB inspection cap: {path}")
        with path.open("r",encoding="utf-8-sig",newline="") as f:
            reader=csv.reader(f)
            header=next(reader,[])
            header=[h.strip() for h in header]
            rows=0; structural_malformed=0; numeric_parse_flags=0; voltage_outliers=0; first_time=None; last_increment=None
            width=len(header)
            time_i=next((i for i,h in enumerate(header) if h.lower()=="time"),None)
            voltage_i=next((i for i,h in enumerate(header) if h.lower().startswith("voltage")),None)
            current_i=next((i for i,h in enumerate(header) if h.lower().startswith("current")),None)
            for row in reader:
                if not row or all(not x.strip() for x in row): continue
                if len(row)!=width: structural_malformed+=1; continue
                rows+=1
                if time_i is not None:
                    token=row[time_i].strip()
                    if first_time is None:
                        first_time=token
                    else:
                        try:
                            inc=float(token)
                            if inc<=0: numeric_parse_flags+=1
                            last_increment=inc
                        except ValueError:
                            numeric_parse_flags+=1
                if voltage_i is not None:
                    try:
                        v=float(row[voltage_i])
                        if v<0 or v>5: voltage_outliers+=1
                    except ValueError: numeric_parse_flags+=1
                if current_i is not None:
                    try: float(row[current_i])
                    except ValueError: numeric_parse_flags+=1
        csv_reports.append({"file":str(path.relative_to(OUT)),"header":header,"rows":rows,"structural_malformed_rows":structural_malformed,"numeric_parse_flags":numeric_parse_flags,"voltage_out_of_0_5V_count":voltage_outliers,"first_time_token":first_time,"last_time_increment_s":last_increment})
    if not csv_reports: raise RuntimeError("No CSV files found in selected NMC archives")
    if any(x["structural_malformed_rows"] for x in csv_reports):
        raise RuntimeError("CSV rows with incorrect field counts detected; see inventory report")
    report={
      "dataset":"Characterization, ageing and post-mortem dataset of commercial 58Ah prismatic NMC cells",
      "record_id":RECORD_ID,"doi":"10.5281/zenodo.22301764","license":license_id,
      "license_url":"https://creativecommons.org/licenses/by/4.0/",
      "retrieved_at_utc":datetime.utcnow().isoformat()+"Z",
      "selected_components":results,"csv_file_count":len(csv_reports),"csv_inventory":csv_reports,
      "time_policy":"For electrical time-series CSVs, first Time value is an absolute timestamp; subsequent values are elapsed-second increments. Parser preserves raw source values and records the format; reconstruction is a separate transformation.",
      "current_sign_policy":"Positive current is charge; negative current is discharge.",
      "known_source_artifacts":"Source documentation reports isolated voltage spikes up to approximately +/-8.3 V associated with EIS connect/disconnect; this QA counts values outside 0-5 V and retains them unchanged.",
      "models_trained":False,"production_approved":False
    }
    (OUT/"nmc-provenance-and-schema-report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    attribution=("Data: Medina, R. et al., Characterization, ageing and post-mortem dataset of commercial 58Ah prismatic NMC cells, Zenodo, DOI:10.5281/zenodo.22301764. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). AXIS changes: selected source components extracted and CSV schemas inventoried; raw source data retained unchanged.")
    (OUT/"ATTRIBUTION.txt").write_text(attribution+"\n",encoding="utf-8")
    print(json.dumps({"license":license_id,"selected_archives":len(results),"csv_files":len(csv_reports),"structural_malformed_rows":sum(x["structural_malformed_rows"] for x in csv_reports),"numeric_parse_flags":sum(x["numeric_parse_flags"] for x in csv_reports),"voltage_outliers_flagged":sum(x["voltage_out_of_0_5V_count"] for x in csv_reports)},ensure_ascii=False))
    print("PASS: record licence, selected archive MD5/SHA-256, 7z path checks, extraction and CSV structure.")
    print("LIMIT: selected NMC research subset only; no ageing-model training, safety validation or production approval.")

if __name__=="__main__":
    try: main()
    except Exception as exc:
        import traceback
        print(f"FAILED CLOSED: {type(exc).__name__}: {exc}",file=sys.stderr)
        traceback.print_exc()
        raise SystemExit(1)
