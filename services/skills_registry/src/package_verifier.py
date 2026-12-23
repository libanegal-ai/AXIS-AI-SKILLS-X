"""Offline, non-executing integrity checks for AXIS Skill ZIP packages.

This module inspects archive structure and embedded manifest bytes only. It
never imports, installs, extracts, or executes package code.
"""
from __future__ import annotations

import hashlib
import json
import re
import stat
import zipfile
from io import BytesIO
from typing import Any, Mapping

_SHA256 = re.compile(r"^[a-f0-9]{64}$")
_MANIFEST_PATH = "manifest.json"


class SkillPackageVerificationError(ValueError):
    """Package is malformed, unsafe to inspect, or does not match registry metadata."""


class SkillPackageVerifier:
    def __init__(self, *, max_archive_bytes: int = 25 * 1024 * 1024,
                 max_uncompressed_bytes: int = 100 * 1024 * 1024,
                 max_files: int = 500, max_compression_ratio: int = 100):
        for name, value in {
            "max_archive_bytes": max_archive_bytes,
            "max_uncompressed_bytes": max_uncompressed_bytes,
            "max_files": max_files,
            "max_compression_ratio": max_compression_ratio,
        }.items():
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError(name + " must be a positive integer")
        self.max_archive_bytes = max_archive_bytes
        self.max_uncompressed_bytes = max_uncompressed_bytes
        self.max_files = max_files
        self.max_compression_ratio = max_compression_ratio

    @staticmethod
    def _safe_name(name: str) -> bool:
        if not name or "\\" in name or name.startswith("/"):
            return False
        parts = name.split("/")
        return all(part not in {"", ".", ".."} for part in parts if part != "")

    def verify(self, package_bytes: bytes, *, expected_package_sha256: str,
               expected_manifest_sha256: str) -> dict[str, Any]:
        if not isinstance(package_bytes, bytes) or not package_bytes:
            raise SkillPackageVerificationError("package must be non-empty bytes")
        if len(package_bytes) > self.max_archive_bytes:
            raise SkillPackageVerificationError("compressed package exceeds configured size limit")
        if not isinstance(expected_package_sha256, str) or not _SHA256.fullmatch(expected_package_sha256):
            raise SkillPackageVerificationError("expected package digest must be lowercase SHA-256")
        if not isinstance(expected_manifest_sha256, str) or not _SHA256.fullmatch(expected_manifest_sha256):
            raise SkillPackageVerificationError("expected manifest digest must be lowercase SHA-256")
        actual_package_digest = hashlib.sha256(package_bytes).hexdigest()
        if actual_package_digest != expected_package_sha256:
            raise SkillPackageVerificationError("package digest does not match registry metadata")

        try:
            archive = zipfile.ZipFile(BytesIO(package_bytes), "r")
        except (zipfile.BadZipFile, OSError, ValueError):
            raise SkillPackageVerificationError("package is not a valid ZIP archive") from None

        with archive:
            entries = archive.infolist()
            if not entries or len(entries) > self.max_files:
                raise SkillPackageVerificationError("archive file count is outside configured limits")
            names = set()
            total = 0
            manifest_info = None
            for info in entries:
                name = info.filename
                if not self._safe_name(name):
                    raise SkillPackageVerificationError("archive contains an unsafe path")
                if name in names:
                    raise SkillPackageVerificationError("archive contains duplicate paths")
                names.add(name)
                if info.flag_bits & 0x1:
                    raise SkillPackageVerificationError("encrypted ZIP entries are not supported")
                mode = (info.external_attr >> 16) & 0xFFFF
                if stat.S_ISLNK(mode):
                    raise SkillPackageVerificationError("symbolic links are not permitted")
                if info.is_dir():
                    continue
                total += info.file_size
                if total > self.max_uncompressed_bytes:
                    raise SkillPackageVerificationError("uncompressed package exceeds configured size limit")
                if info.file_size and info.compress_size == 0:
                    raise SkillPackageVerificationError("invalid zero-size compressed entry")
                if info.compress_size and info.file_size > info.compress_size * self.max_compression_ratio:
                    raise SkillPackageVerificationError("archive compression ratio exceeds configured limit")
                if name == _MANIFEST_PATH:
                    manifest_info = info

            if manifest_info is None:
                raise SkillPackageVerificationError("root manifest.json is required")
            try:
                manifest_bytes = archive.read(manifest_info)
                manifest = json.loads(manifest_bytes.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError, RuntimeError, zipfile.BadZipFile):
                raise SkillPackageVerificationError("manifest.json must be valid UTF-8 JSON") from None
            if not isinstance(manifest, dict):
                raise SkillPackageVerificationError("manifest.json must contain a JSON object")
            actual_manifest_digest = hashlib.sha256(
                json.dumps(manifest, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False, allow_nan=False).encode("utf-8")
            ).hexdigest()
            if actual_manifest_digest != expected_manifest_sha256:
                raise SkillPackageVerificationError("embedded manifest does not match registry digest")
            return {
                "integrity_status": "PACKAGE_INTEGRITY_VERIFIED",
                "package_sha256": actual_package_digest,
                "manifest_sha256": actual_manifest_digest,
                "file_count": sum(1 for item in entries if not item.is_dir()),
                "uncompressed_bytes": total,
                "manifest": manifest,
                "execution_performed": False,
                "security_review_performed": False,
                "publisher_identity_verified": False,
            }
