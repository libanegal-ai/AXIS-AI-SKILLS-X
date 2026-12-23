import hashlib
import io
import json
import unittest
import zipfile

from package_verifier import SkillPackageVerificationError, SkillPackageVerifier


def build_package(manifest, extra=None):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest, separators=(",", ":"), ensure_ascii=False))
        for name, body in (extra or {}).items():
            archive.writestr(name, body)
    return buffer.getvalue()


def canonical_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


class PackageVerifierTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {"skill": {"id": "axis.example"}, "manifestVersion": "1.0.0"}
        self.package = build_package(self.manifest)
        self.verifier = SkillPackageVerifier()
        self.kwargs = {
            "expected_package_sha256": hashlib.sha256(self.package).hexdigest(),
            "expected_manifest_sha256": canonical_digest(self.manifest),
        }

    def test_valid_package_integrity(self):
        result = self.verifier.verify(self.package, **self.kwargs)
        self.assertEqual(result["integrity_status"], "PACKAGE_INTEGRITY_VERIFIED")
        self.assertFalse(result["execution_performed"])
        self.assertFalse(result["publisher_identity_verified"])

    def test_package_digest_mismatch(self):
        with self.assertRaisesRegex(SkillPackageVerificationError, "package digest"):
            self.verifier.verify(self.package, expected_package_sha256="0" * 64,
                                 expected_manifest_sha256=self.kwargs["expected_manifest_sha256"])

    def test_manifest_digest_mismatch(self):
        with self.assertRaisesRegex(SkillPackageVerificationError, "embedded manifest"):
            self.verifier.verify(self.package, expected_package_sha256=self.kwargs["expected_package_sha256"],
                                 expected_manifest_sha256="0" * 64)

    def test_invalid_zip(self):
        with self.assertRaisesRegex(SkillPackageVerificationError, "valid ZIP"):
            self.verifier.verify(b"not zip", expected_package_sha256=hashlib.sha256(b"not zip").hexdigest(),
                                 expected_manifest_sha256=self.kwargs["expected_manifest_sha256"])

    def test_missing_manifest(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("README.md", "hello")
        package = buffer.getvalue()
        with self.assertRaisesRegex(SkillPackageVerificationError, "manifest.json"):
            self.verifier.verify(package, expected_package_sha256=hashlib.sha256(package).hexdigest(),
                                 expected_manifest_sha256=self.kwargs["expected_manifest_sha256"])

    def test_path_traversal_rejected(self):
        package = build_package(self.manifest, {"../escape.txt": "no"})
        with self.assertRaisesRegex(SkillPackageVerificationError, "unsafe path"):
            self.verifier.verify(package, expected_package_sha256=hashlib.sha256(package).hexdigest(),
                                 expected_manifest_sha256=self.kwargs["expected_manifest_sha256"])

    def test_duplicate_paths_rejected(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("manifest.json", json.dumps(self.manifest))
            archive.writestr("manifest.json", json.dumps(self.manifest))
        package = buffer.getvalue()
        with self.assertRaisesRegex(SkillPackageVerificationError, "duplicate"):
            self.verifier.verify(package, expected_package_sha256=hashlib.sha256(package).hexdigest(),
                                 expected_manifest_sha256=self.kwargs["expected_manifest_sha256"])

    def test_archive_size_limit(self):
        verifier = SkillPackageVerifier(max_archive_bytes=4)
        with self.assertRaisesRegex(SkillPackageVerificationError, "compressed package"):
            verifier.verify(self.package, **self.kwargs)

    def test_uncompressed_size_limit(self):
        package = build_package(self.manifest, {"payload.txt": "x" * 500})
        verifier = SkillPackageVerifier(max_uncompressed_bytes=100)
        with self.assertRaisesRegex(SkillPackageVerificationError, "uncompressed package"):
            verifier.verify(package, expected_package_sha256=hashlib.sha256(package).hexdigest(),
                            expected_manifest_sha256=self.kwargs["expected_manifest_sha256"])

    def test_compression_ratio_limit(self):
        package = build_package(self.manifest, {"payload.txt": "A" * 50000})
        verifier = SkillPackageVerifier(max_compression_ratio=2)
        with self.assertRaisesRegex(SkillPackageVerificationError, "compression ratio"):
            verifier.verify(package, expected_package_sha256=hashlib.sha256(package).hexdigest(),
                            expected_manifest_sha256=self.kwargs["expected_manifest_sha256"])

    def test_non_object_manifest_rejected(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("manifest.json", "[]")
        package = buffer.getvalue()
        with self.assertRaisesRegex(SkillPackageVerificationError, "JSON object"):
            self.verifier.verify(package, expected_package_sha256=hashlib.sha256(package).hexdigest(),
                                 expected_manifest_sha256=hashlib.sha256(b"[]").hexdigest())


if __name__ == "__main__":
    unittest.main()
