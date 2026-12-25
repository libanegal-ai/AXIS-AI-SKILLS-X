#!/usr/bin/env python3
"""Licence-verified, provenance-preserving Zenodo dataset downloader.

Downloads are opt-in. This utility does not parse, clean, train, or certify data.
Use a disposable staging directory and review the source licence before use.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

APPROVED = {
    "22301764": {
        "id": "zenodo-22301764-nmc-58ah",
        "license": "CC-BY-4.0",
        "doi": "10.5281/zenodo.22301764",
    },
    "18405243": {
        "id": "zenodo-18405243-p45b-1s4p",
        "license": "CC-BY-4.0",
        "doi": "10.5281/zenodo.18405243",
    },
}
ZENODO_API = "https://zenodo.org/api/records/"
LICENSE_ALIASES = {"cc-by-4.0", "CC-BY-4.0", "CC BY 4.0"}


def fetch_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "AXIS-OpenBatteryData-Ingest/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    if not cleaned or cleaned in {".", ".."}:
        raise ValueError("Unsafe or empty source filename")
    return cleaned


def download(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "AXIS-OpenBatteryData-Ingest/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response, destination.open("wb") as output:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            output.write(chunk)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", required=True, choices=sorted(APPROVED))
    parser.add_argument("--output", type=Path, default=Path("staging/open-battery-datasets"))
    parser.add_argument("--file", action="append", dest="files", help="Exact source filename to download; repeat as needed")
    parser.add_argument("--all-files", action="store_true", help="Download every file (NMC record is about 4.7 GB)")
    args = parser.parse_args()

    record_id = args.record
    policy = APPROVED[record_id]
    metadata = fetch_json(ZENODO_API + record_id)
    license_info = metadata.get("metadata", {}).get("license") or {}
    license_id = license_info.get("id") if isinstance(license_info, dict) else str(license_info)
    if license_id not in LICENSE_ALIASES:
        raise SystemExit(f"BLOCKED: source licence {license_id!r} does not match approved {policy['license']}")

    files = metadata.get("files", {}).get("entries", [])
    if not files:
        raise SystemExit("BLOCKED: source record has no downloadable file entries")
    if args.all_files:
        selected = files
    elif args.files:
        requested = set(args.files)
        selected = [item for item in files if item.get("key") in requested]
        missing = requested - {item.get("key") for item in selected}
        if missing:
            raise SystemExit("BLOCKED: requested filenames not present: " + ", ".join(sorted(missing)))
    else:
        raise SystemExit("No files selected. Supply --file <exact-name>; use --all-files only after reviewing size.")

    record_dir = args.output / policy["id"]
    record_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "dataset_id": policy["id"],
        "record_id": record_id,
        "doi": policy["doi"],
        "license": license_id,
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_record_url": f"https://zenodo.org/records/{record_id}",
        "files": [],
        "processing_status": "downloaded_raw_only",
        "production_approved": False
    }

    for item in selected:
        filename = safe_name(item["key"])
        target = record_dir / filename
        if target.exists():
            raise SystemExit(f"Refusing to overwrite existing file: {target}")
        download(item["links"]["self"], target)
        actual_size = target.stat().st_size
        expected_size = item.get("size")
        if expected_size is not None and actual_size != expected_size:
            target.unlink(missing_ok=True)
            raise SystemExit(f"Size mismatch for {filename}: expected {expected_size}, got {actual_size}")
        manifest["files"].append({
            "source_filename": item["key"],
            "local_filename": filename,
            "bytes": actual_size,
            "sha256": sha256_file(target),
            "source_checksum": item.get("checksum"),
            "source_url": item["links"]["self"]
        })
        time.sleep(0.2)

    manifest_path = record_dir / "provenance-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Downloaded {len(manifest['files'])} file(s) to {record_dir}")
    print(f"Provenance manifest: {manifest_path}")
    print("NOTICE: raw dataset only; no parsing, validation, model training, or production approval was performed.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError) as exc:
        print(f"INGESTION FAILED CLOSED: {exc}", file=sys.stderr)
        raise SystemExit(2)
