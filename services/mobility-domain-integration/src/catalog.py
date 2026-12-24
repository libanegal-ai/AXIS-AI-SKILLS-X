"""Read-only AXIS mobility Skill catalog and deterministic package builder.

This adapter validates repository packages and produces ZIP bytes suitable for
handoff to the existing tenant-scoped registry/package-verifier services.
It does not write to a database, publish a package, execute Skill code, or
approve a release.
"""
from __future__ import annotations
import hashlib, io, json, zipfile
from pathlib import Path
from typing import Any
from manifest_validator import SkillManifestValidator

DOMAINS=("aviation","maritime","railway","heavy-equipment","public-transport","micromobility","safety-security")

class CatalogError(ValueError): pass

def canonical_json(value: Any) -> bytes:
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")

def load_catalog(repository_root: Path, manifest_schema: dict) -> list[dict]:
    root=Path(repository_root)
    validator=SkillManifestValidator(manifest_schema)
    records=[]
    for domain in DOMAINS:
        domain_root=root/"skills"/domain
        for package in sorted(p for p in domain_root.iterdir() if p.is_dir()):
            manifest_path=package/"manifest.json"
            if not manifest_path.is_file():
                raise CatalogError(f"manifest missing: {manifest_path.relative_to(root)}")
            try: manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
            except (UnicodeDecodeError,json.JSONDecodeError) as exc: raise CatalogError(f"invalid manifest: {manifest_path}") from exc
            try: validated=validator.validate(manifest)
            except Exception as exc: raise CatalogError(f"manifest rejected: {manifest_path}: {exc}") from exc
            skill=manifest["skill"]
            if skill["domain"]!=domain.replace("-", "_"): raise CatalogError(f"domain mismatch: {skill['id']}")
            schemas={}
            for name in ("inputSchema","outputSchema"):
                ref=manifest["interfaces"][name].get("$ref")
                if not isinstance(ref,str) or not ref.startswith("schemas/") or ".." in Path(ref).parts:
                    raise CatalogError(f"unsafe or missing schema reference: {skill['id']}:{name}")
                schema_path=package/ref
                if not schema_path.is_file(): raise CatalogError(f"schema missing: {skill['id']}:{ref}")
                try: schemas[name]=json.loads(schema_path.read_text(encoding="utf-8"))
                except (UnicodeDecodeError,json.JSONDecodeError) as exc: raise CatalogError(f"invalid schema: {schema_path}") from exc
            records.append({"skill_id":validated["skill_id"],"version":validated["skill_version"],
                "domain":domain,"lifecycle_status":manifest["lifecycle"]["status"],
                "manifest":manifest,"schemas":schemas,"package_path":str(package.relative_to(root))})
    return records

def build_package(repository_root: Path, package_relative_path: str) -> dict:
    root=Path(repository_root).resolve()
    package=(root/package_relative_path).resolve()
    if root not in package.parents or not package.is_dir(): raise CatalogError("package path must be inside repository")
    manifest_path=package/"manifest.json"
    if not manifest_path.is_file(): raise CatalogError("manifest.json is required")
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    files=sorted(p for p in package.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    if any(p.is_symlink() for p in files): raise CatalogError("symlinks are not allowed in packages")
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,"w",compression=zipfile.ZIP_STORED) as archive:
        for path in files:
            rel=path.relative_to(package).as_posix()
            info=zipfile.ZipInfo(rel,date_time=(2026,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_STORED
            info.external_attr=0o100644 << 16
            archive.writestr(info,path.read_bytes())
    package_bytes=buffer.getvalue()
    return {"package_bytes":package_bytes,"package_sha256":hashlib.sha256(package_bytes).hexdigest(),
        "manifest_sha256":hashlib.sha256(canonical_json(manifest)).hexdigest(),
        "skill_id":manifest["skill"]["id"],"skill_version":manifest["skill"]["version"]}
