#!/usr/bin/env python3
"""Evidence inventory for AXIS Battery Skills; this is not a legal opinion."""
from __future__ import annotations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills" / "battery-energy"
EXPECTED = 16
errors: list[str] = []
rows: list[dict[str, str]] = []

for manifest_path in sorted(SKILLS.glob("*/manifest.json")):
    package = manifest_path.parent
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{package.name}: invalid manifest: {exc}")
        continue
    notice = package / "LICENSE"
    notice_text = notice.read_text(encoding="utf-8").strip() if notice.is_file() else ""
    rows.append({
        "skill": package.name,
        "skill_id": str(manifest.get("skill_id", "")),
        "status": str(manifest.get("status", "")),
        "rights_status": str(manifest.get("rights_status", "unspecified")),
        "commercialUseAllowed": str(manifest.get("commercialUseAllowed", "unspecified")),
        "license_notice_present": str(bool(notice_text)).lower(),
        "license_notice_type": (
            "rights_status_notice_not_a_licence_grant"
            if "NOT A LICENCE GRANT" in notice_text
            else "other_notice_requires_legal_review" if notice_text else "missing"
        ),
    })
    if not notice_text:
        errors.append(f"{package.name}: missing or empty LICENSE notice")
    if manifest.get("commercialUseAllowed") is not False:
        errors.append(f"{package.name}: commercialUseAllowed must remain false until release approval")
    if manifest.get("rights_status") != "pending_documented_permission":
        errors.append(f"{package.name}: rights_status must be explicitly reviewed; found {manifest.get('rights_status')!r}")

if len(rows) != EXPECTED:
    errors.append(f"expected {EXPECTED} Battery Skill manifests, found {len(rows)}")

print(json.dumps({
    "inventory_type": "repository_evidence_inventory_not_legal_opinion",
    "skill_count": len(rows),
    "skills": rows,
    "release_blockers": errors,
    "release_authorized": False,
}, indent=2))
# Inventory is expected to pass while rights remain explicitly pending.
if errors:
    sys.exit(1)
