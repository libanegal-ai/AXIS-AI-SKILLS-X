#!/usr/bin/env python3
"""Download and inspect the small P45B Zenodo dataset in CI.

This is a staging-only ingestion validation. It verifies record licence,
archive size and MD5, computes SHA-256, safely inventories archive members,
and previews tabular schemas without training models or changing raw data.
"""
from __future__ import annotations
import csv, hashlib, json, os, re, sys, urllib.request, zipfile
from datetime import datetime, timezone
from pathlib import Path

RECORD_ID = "18405243"
EXPECTED_FILE = "1s4p Battery Module Measurement.zip"
MIN_EXPECTED_BYTES = 1_000_000
MAX_EXPECTED_BYTES = 100_000_000  # safety cap for this known ~30 MB source
LICENSES = {"cc-by-4.0", "CC-BY-4.0", "CC BY 4.0"}
API = f"https://zenodo.org/api/records/{RECORD_ID}"
OUT = Path(os.environ.get("AXIS_DATA_DIR", "build/axis-p45b-staging"))
MAX_MEMBER_BYTES = 512 * 1024 * 1024

def request_json(url):
    req = urllib.request.Request(url, headers={"User-Agent":"AXIS-Battery-Data-QA/1.0"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))

def download(url, target):
    req = urllib.request.Request(url, headers={"User-Agent":"AXIS-Battery-Data-QA/1.0"})
    h256, hmd5, total = hashlib.sha256(), hashlib.md5(), 0
    with urllib.request.urlopen(req, timeout=90) as r, target.open("wb") as out:
        while True:
            block = r.read(1024*1024)
            if not block: break
            out.write(block); h256.update(block); hmd5.update(block); total += len(block)
    return total, h256.hexdigest(), hmd5.hexdigest()

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = request_json(API)
    md = meta.get("metadata", {})
    lic = md.get("license") or {}
    if isinstance(lic, list):
        lic_id = next((x.get("id") for x in lic if isinstance(x, dict) and x.get("id")), None)
    elif isinstance(lic, dict):
        lic_id = lic.get("id")
    else:
        lic_id = str(lic)
    if lic_id not in LICENSES:
        raise RuntimeError(f"BLOCKED: unexpected licence {lic_id!r}")
    files_field = meta.get("files", [])
    if isinstance(files_field, dict):
        entries = files_field.get("entries", [])
    elif isinstance(files_field, list):
        entries = files_field
    else:
        entries = []
    matches = [x for x in entries if x.get("key") == EXPECTED_FILE]
    if len(matches) != 1:
        raise RuntimeError(f"BLOCKED: expected exactly one {EXPECTED_FILE!r}; found {len(matches)}")
    item = matches[0]
    if not (MIN_EXPECTED_BYTES <= item.get("size", 0) <= MAX_EXPECTED_BYTES):
        raise RuntimeError(f"BLOCKED: source size outside expected staging bounds: {item.get('size')}")
    archive = OUT / EXPECTED_FILE
    size, sha256, md5 = download(item["links"]["self"], archive)
    if size != item["size"]:
        archive.unlink(missing_ok=True)
        raise RuntimeError(f"SIZE MISMATCH: expected {item['size']}, got {size}")
    source_md5 = (item.get("checksum") or "").split(":")[-1].lower()
    if source_md5 and md5.lower() != source_md5:
        archive.unlink(missing_ok=True)
        raise RuntimeError(f"MD5 MISMATCH: expected {source_md5}, got {md5}")
    inventory = []
    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        if bad:
            raise RuntimeError(f"ZIP CRC FAILURE: {bad}")
        for info in zf.infolist():
            name = info.filename
            path = Path(name)
            if path.is_absolute() or ".." in path.parts:
                raise RuntimeError(f"UNSAFE ZIP MEMBER PATH: {name}")
            if info.file_size > MAX_MEMBER_BYTES:
                raise RuntimeError(f"ZIP MEMBER TOO LARGE FOR AUTOMATED INSPECTION: {name}")
            row = {"name":name, "bytes":info.file_size, "is_dir":info.is_dir()}
            if not info.is_dir() and name.lower().endswith((".csv", ".tsv", ".txt")):
                with zf.open(info) as raw:
                    sample = raw.read(65536).decode("utf-8-sig", errors="replace")
                try:
                    dialect = csv.Sniffer().sniff(sample[:8192], delimiters=",;\\t")
                    reader = csv.reader(sample.splitlines(), dialect)
                    row["delimiter"] = repr(dialect.delimiter)
                    row["header_preview"] = next(reader, [])
                    row["sample_rows_preview"] = [next(reader, []) for _ in range(2)]
                except (csv.Error, StopIteration):
                    row["text_preview"] = sample[:300]
            inventory.append(row)
    result = {
      "dataset":"P45B 1s4p Battery Module Measurement",
      "record_id":RECORD_ID,
      "doi":"10.5281/zenodo.18405243",
      "authors":["Milan Plzák","Šimon Berta","Andrej Ürge","Martin Baťa"],
      "license":lic_id,
      "license_url":"https://creativecommons.org/licenses/by/4.0/",
      "retrieved_at_utc":datetime.now(timezone.utc).isoformat(),
      "source_file":EXPECTED_FILE,
      "bytes":size,"source_md5":md5,"sha256":sha256,
      "zip_crc":"passed",
      "archive_members":inventory,
      "processing":"archive integrity and schema inventory only; raw values unchanged",
      "models_trained":False,"production_approved":False
    }
    (OUT/"provenance-and-schema-report.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"license":lic_id,"bytes":size,"md5":md5,"sha256":sha256,"members":len(inventory),"report":str(OUT/"provenance-and-schema-report.json")},ensure_ascii=False))
    print("PASS: source licence, download size, checksum and ZIP CRC verified.")
    print("LIMIT: this is dataset-ingestion QA, not battery-model validation or production approval.")

if __name__ == "__main__":
    try: main()
    except Exception as exc:
        import traceback
        print(f"FAILED CLOSED: {type(exc).__name__}: {exc}", file=sys.stderr)
        traceback.print_exc()
        raise SystemExit(1)
