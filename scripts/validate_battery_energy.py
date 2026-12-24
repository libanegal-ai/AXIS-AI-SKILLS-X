#!/usr/bin/env python3
"""Repository-level conformance checks for AXIS Battery & Energy Skill packages.

This validates package structure, manifest entrypoints and JSON Schema documents,
then runs each package's standard-library unittest suite in its own directory.
It does not establish battery-domain validity, safety, certification or production
readiness.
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


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)


def main() -> int:
    packages = sorted(path for path in SKILLS_ROOT.iterdir() if path.is_dir())
    errors = 0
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
                entrypoint = manifest.get("entrypoint")
                if not isinstance(entrypoint, str) or ":" not in entrypoint:
                    raise ValueError("entrypoint must use path:function form")
                module_path, function_name = entrypoint.split(":", 1)
                target = package / module_path
                if not target.is_file():
                    raise ValueError(f"entrypoint module does not exist: {module_path}")
                if not function_name.isidentifier():
                    raise ValueError("entrypoint function is not a valid identifier")
                if manifest.get("read_only") is not True:
                    raise ValueError("battery Skill must remain read_only")
                if manifest.get("human_review_required") is not True:
                    raise ValueError("human_review_required must remain true")
                if manifest.get("safety_class") != "informational_only":
                    raise ValueError("safety_class must remain informational_only")
            except Exception as exc:
                fail(f"{package.name}: invalid manifest: {exc}")
                errors += 1

        for schema_name in ("input.schema.json", "output.schema.json"):
            schema_path = package / "schemas" / schema_name
            if schema_path.is_file():
                try:
                    schema = json.loads(schema_path.read_text(encoding="utf-8"))
                    jsonschema.Draft202012Validator.check_schema(schema)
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
