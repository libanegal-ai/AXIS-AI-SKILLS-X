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
    skill = manifest.get("skill", {}) if isinstance(manifest.get("skill"), dict) else {}
    licensing = manifest.get("licensing", {}) if isinstance(manifest.get("licensing"), dict) else {}
    notice = package / "LICENSE"
    notice_text = notice.read_text(encoding="utf-8").strip() if notice.is_file() else ""
    commercial = manifest.get("commercialUseAllowed", licensing.get("commercialUseAllowed"))
    rights = manifest.get("rights_status") or licensing.get("spdxExpression") or "unspecified"
    rows.append({
        "skill": package.name,
        "skill_id": str(manifest.get("skill_id") or skill.get("id") or ""),
        "status": str(manifest.get("status") or (manifest.get("lifecycle") or {}).get("status") or ""),
        "rights_status": str(rights),
        "commercialUseAllowed": str(commercial),
        "license_notice_present": str(bool(notice_text)).lower(),
        "license_notice_type": (
            "rights_status_notice_not_a_licence_grant"
            if "NOT A LICENCE GRANT" in notice_text
            else "other_notice_requires_legal_review" if notice_text else "missing"
        ),
    })
    if not notice_text:
        errors.append(f"{package.name}: missing or empty LICENSE notice")
    if commercial is not False:
        errors.append(f"{package.name}: commercialUseAllowed must be explicitly false until release approval")
    if not isinstance(rights, str) or not rights.strip() or rights == "unspecified":
        errors.append(f"{package.name}: explicit rights status/licensing marker missing")

if len(rows) != EXPECTED:
    errors.append(f"expected {EXPECTED} Battery Skill manifests, found {len(rows)}")

print(json.dumps({
    "inventory_type": "repository_evidence_inventory_not_legal_opinion",
    "skill_count": len(rows),
    "skills": rows,
    "release_blockers": errors,
    "release_authorized": False,
}, indent=2))
# Pending rights are valid inventory findings, never an approval.
if errors:
    sys.exit(1)
