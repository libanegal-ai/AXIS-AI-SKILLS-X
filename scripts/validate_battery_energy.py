#!/usr/bin/env python3
"""Repository-level conformance checks for AXIS Battery & Energy Skill packages.

Supports both the original flat manifest and the newer manifestVersion 1.0.0
execution contract. This validates package structure, callable entrypoints,
JSON Schema documents and package unit suites. It does not establish
battery-domain validity, safety, certification or production readiness.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "skills" / "battery-energy"
REQUIRED_FILES = (
    "manifest.json",
    "SKILL.md",
    "LICENSE",
    "docs/permissions.md",
    "schemas/input.schema.json",
    "schemas/output.schema.json",
)
EXPECTED_PACKAGE_COUNT = 16
RIGHTS_REGISTER = SKILLS_ROOT / "rights" / "RIGHTS-AND-LICENSING-REGISTER.md"


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)


def validate_manifest(package: Path, manifest: dict) -> None:
    """Validate flat and nested execution manifest contracts."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest root must be an object")

    execution = manifest.get("execution", {})
    if not isinstance(execution, dict):
        raise ValueError("execution must be an object")

    # Newer package contract stores the callable under execution.entrypoint.
    if isinstance(execution.get("entrypoint"), str):
        entrypoint = execution["entrypoint"]
        if execution.get("networkAccess", False) is not False:
            raise ValueError("networkAccess must be false for reference Skills")
        permissions = manifest.get("permissions", {})
        if not isinstance(permissions, dict):
            raise ValueError("permissions must be an object")
        if permissions.get("tenantIsolationRequired") is not True:
            raise ValueError("tenantIsolationRequired must be true")
        if permissions.get("externalServices", []) != []:
            raise ValueError("externalServices must remain empty for reference Skills")
        risk = manifest.get("risk", {})
        if not isinstance(risk, dict) or risk.get("safetyImpact") not in ("none", "indirect"):
            raise ValueError("safetyImpact must be none or indirect")
        lifecycle = manifest.get("lifecycle", {})
        if not isinstance(lifecycle, dict) or lifecycle.get("status") != "draft":
            raise ValueError("manifest lifecycle must remain draft until release approval")
        licensing = manifest.get("licensing", {})
        if not isinstance(licensing, dict) or licensing.get("commercialUseAllowed") is not False:
            raise ValueError("commercialUseAllowed must remain false pending rights clearance")
    else:
        entrypoint = manifest.get("entrypoint")
        # Two existing flat contracts are supported: root-level read_only fields,
        # and the earlier execution.readOnly local-reference contract.
        if manifest.get("read_only") is True:
            if manifest.get("human_review_required") is not True:
                raise ValueError("human_review_required must remain true")
            if manifest.get("safety_class") != "informational_only":
                raise ValueError("safety_class must remain informational_only")
        else:
            if execution.get("readOnly") is not True:
                raise ValueError("execution.readOnly must remain true")
            if execution.get("network") is not False:
                raise ValueError("execution.network must remain false")
            if execution.get("persistence") is not False:
                raise ValueError("execution.persistence must remain false")
            if execution.get("deviceControl") is not False:
                raise ValueError("execution.deviceControl must remain false")
        if manifest.get("commercialUseAllowed") is not False:
            raise ValueError("commercialUseAllowed must remain false pending rights clearance")

    if not isinstance(entrypoint, str) or ":" not in entrypoint:
        raise ValueError("entrypoint must use path:function form")
    module_path, function_name = entrypoint.split(":", 1)
    target = package / module_path
    if not target.is_file():
        raise ValueError(f"entrypoint module does not exist: {module_path}")
    if not function_name.isidentifier():
        raise ValueError("entrypoint function is not a valid identifier")
    source = target.read_text(encoding="utf-8")
    if f"def {function_name}(" not in source and f"async def {function_name}(" not in source:
        raise ValueError(f"entrypoint function not declared in module: {function_name}")


def main() -> int:
    packages = sorted(path for path in SKILLS_ROOT.iterdir() if path.is_dir() and (path / "manifest.json").is_file())
    errors = 0
    if not RIGHTS_REGISTER.is_file():
        fail(f"missing package rights register: {RIGHTS_REGISTER.relative_to(ROOT)}")
        errors += 1
    else:
        rights_text = RIGHTS_REGISTER.read_text(encoding="utf-8")
        for package in packages:
            if f"`{package.name}`" not in rights_text:
                fail(f"rights register does not list package: {package.name}")
                errors += 1

    if len(packages) != EXPECTED_PACKAGE_COUNT:
        fail(f"expected {EXPECTED_PACKAGE_COUNT} packages, found {len(packages)}")
        errors += 1

    try:
        import jsonschema
    except ImportError:
        fail("jsonschema dependency is required; install requirements-battery-ci.txt")
        return 2

    for package in packages:
        print(f"\n=== {package.name} ===")
        for relative in REQUIRED_FILES:
            if not (package / relative).is_file():
                fail(f"{package.name}: missing {relative}")
                errors += 1

        manifest_path = package / "manifest.json"
        if manifest_path.is_file():
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                validate_manifest(package, manifest)
                print("Manifest contract: valid")
            except Exception as exc:
                fail(f"{package.name}: invalid manifest: {exc}")
                errors += 1

        for schema_name in ("input.schema.json", "output.schema.json"):
            schema_path = package / "schemas" / schema_name
            if schema_path.is_file():
                try:
                    schema = json.loads(schema_path.read_text(encoding="utf-8"))
                    jsonschema.Draft202012Validator.check_schema(schema)
                    print(f"JSON Schema Draft 2020-12: valid ({schema_name})")
                except Exception as exc:
                    fail(f"{package.name}/{schema_name}: {exc}")
                    errors += 1

        tests_dir = package / "tests"
        test_files = sorted(tests_dir.glob("test_*.py")) if tests_dir.is_dir() else []
        if not test_files:
            fail(f"{package.name}: no test_*.py modules found")
            errors += 1
        else:
            result = subprocess.run(
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"],
                cwd=package,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )
            print(result.stdout)
            if result.returncode:
                fail(f"{package.name}: unittest discovery failed (exit {result.returncode})")
                errors += 1

    if errors:
        print(f"\nBattery conformance failed: {errors} issue(s).")
        return 1
    print(f"\nBattery conformance passed for {len(packages)} packages.")
    print("This result is engineering CI evidence only, not production or safety approval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
