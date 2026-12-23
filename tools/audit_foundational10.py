#!/usr/bin/env python3
"""Static repository conformance audit for AXIS Foundational Skills 1–10.

Uses only the Python standard library. It checks repository structure and JSON
syntax; it does not perform JSON Schema metaschema validation or execute Skills.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "skills" / "foundational"
EXPECTED = [
    ("FND-001", "mobility-data-interpretation", "axis.foundational.mobility-data-interpretation"),
    ("FND-002", "universal-asset-identity", "axis.foundational.universal-asset-identity"),
    ("FND-003", "mobility-context-understanding", "axis.foundational.mobility-context-understanding"),
    ("FND-004", "multi-source-evidence-analysis", "axis.foundational.multi-source-evidence-analysis"),
    ("FND-005", "mobility-event-reasoning", "axis.foundational.mobility-event-reasoning"),
    ("FND-006", "predictive-intelligence", "axis.foundational.predictive-intelligence"),
    ("FND-007", "simulation-scenario-intelligence", "axis.foundational.simulation-scenario-intelligence"),
    ("FND-008", "human-approval-escalation", "axis.foundational.human-approval-escalation"),
    ("FND-009", "cross-system-interoperability", "axis.foundational.cross-system-interoperability"),
    ("FND-010", "explainable-mobility-decision-support", "axis.foundational.explainable-mobility-decision-support"),
]
MANIFEST_REQUIRED = {
    "manifestVersion", "skill", "publisher", "interfaces", "execution",
    "permissions", "risk", "licensing", "lifecycle",
}


def load_json(path: Path, issues: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        issues.append(f"MISSING: {path.relative_to(ROOT)}")
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        issues.append(f"INVALID_JSON: {path.relative_to(ROOT)} ({type(exc).__name__})")
    return None


def main() -> int:
    issues: list[str] = []
    checked_schemas = 0
    checked_entrypoints = 0
    checked_test_files = 0
    checked_catalogues = 0
    ids: set[str] = set()
    manifest_schema_path = ROOT / "standards" / "skill-manifest" / "skill-manifest.schema.json"
    manifest_schema = load_json(manifest_schema_path, issues)
    if not isinstance(manifest_schema, dict):
        issues.append("MANIFEST_SCHEMA_NOT_OBJECT")
    elif not MANIFEST_REQUIRED.issubset(set(manifest_schema.get("required", []))):
        issues.append("MANIFEST_SCHEMA_REQUIRED_FIELDS_INCOMPLETE")

    for fnd, directory, expected_id in EXPECTED:
        package = BASE / directory
        manifest_path = package / "manifest.json"
        manifest = load_json(manifest_path, issues)
        if not isinstance(manifest, dict):
            continue
        missing = MANIFEST_REQUIRED - set(manifest)
        if missing:
            issues.append(f"{fnd}: MANIFEST_MISSING_KEYS {sorted(missing)}")
        skill = manifest.get("skill", {})
        skill_id = skill.get("id") if isinstance(skill, dict) else None
        if skill_id != expected_id:
            issues.append(f"{fnd}: SKILL_ID_MISMATCH expected={expected_id} actual={skill_id}")
        if skill_id in ids:
            issues.append(f"{fnd}: DUPLICATE_SKILL_ID {skill_id}")
        if isinstance(skill_id, str):
            ids.add(skill_id)
        metadata = manifest.get("metadata", {})
        if not isinstance(metadata, dict) or metadata.get("foundationalSkill") != fnd:
            issues.append(f"{fnd}: FOUNDATIONAL_LABEL_MISMATCH")
        execution = manifest.get("execution", {})
        interfaces = manifest.get("interfaces", {})
        licensing = manifest.get("licensing", {})
        lifecycle = manifest.get("lifecycle", {})
        if not isinstance(execution, dict) or execution.get("networkAccess") is not False:
            issues.append(f"{fnd}: NETWORK_ACCESS_NOT_EXPLICITLY_DISABLED")
        if not isinstance(licensing, dict) or licensing.get("commercialUseAllowed") is not False:
            issues.append(f"{fnd}: COMMERCIAL_RIGHTS_FLAG_NOT_RESTRICTED")
        if not isinstance(lifecycle, dict) or lifecycle.get("status") != "draft":
            issues.append(f"{fnd}: UNEXPECTED_LIFECYCLE_STATUS")
        entrypoint = execution.get("entrypoint") if isinstance(execution, dict) else None
        if not isinstance(entrypoint, str) or not (package / entrypoint).is_file():
            issues.append(f"{fnd}: ENTRYPOINT_MISSING {entrypoint}")
        else:
            checked_entrypoints += 1
        for label in ("inputSchema", "outputSchema"):
            ref = interfaces.get(label) if isinstance(interfaces, dict) else None
            relative = ref.get("$ref") if isinstance(ref, dict) else None
            if not isinstance(relative, str):
                issues.append(f"{fnd}: {label}_REF_MISSING")
                continue
            schema_path = package / relative
            schema = load_json(schema_path, issues)
            if isinstance(schema, dict):
                checked_schemas += 1
                if schema.get("type") != "object" or not isinstance(schema.get("required"), list):
                    issues.append(f"{fnd}: {label}_SCHEMA_SHAPE_INVALID")
        test_files = list((package / "tests").glob("test_*.py"))
        if not test_files:
            issues.append(f"{fnd}: UNIT_TEST_FILE_MISSING")
        else:
            checked_test_files += len(test_files)
        catalogue = package / "tests" / "test-cases.yaml"
        if not catalogue.is_file():
            issues.append(f"{fnd}: ACCEPTANCE_CATALOGUE_MISSING")
        else:
            checked_catalogues += 1

    report = {
        "audit": "AXIS Foundational 10 static conformance audit",
        "expected_skills": len(EXPECTED),
        "unique_skill_ids": len(ids),
        "entrypoints_found": checked_entrypoints,
        "json_schemas_parsed": checked_schemas,
        "unit_test_files_found": checked_test_files,
        "acceptance_catalogues_found": checked_catalogues,
        "issues": issues,
        "status": "pass" if not issues else "fail",
        "limitations": [
            "JSON files are parsed for syntax and basic structure only; JSON Schema metaschema validation is not performed.",
            "YAML catalogues are checked for presence only; YAML parsing and case execution are not performed.",
            "Unit tests, security reviews, domain validation, licensing review and production deployment are outside this static audit.",
        ],
    }
    print(json.dumps(report, indent=2))
    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main())
