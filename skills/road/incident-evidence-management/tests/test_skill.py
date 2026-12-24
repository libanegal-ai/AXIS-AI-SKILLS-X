import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skill import build_incident_record

BASE = {"incident_ref":"incident-001","incident_type":"road_obstruction","jurisdiction_ref":"jur-01","report_source_ref":"synthetic-report","reported_at":"2026-12-24T10:00:00Z","status":"reported","evidence_refs":[{"evidence_ref":"ev-01","evidence_type":"photo_ref","captured_at":"2026-12-24T09:55:00Z","content_sha256":"a"*64}]}

class IncidentEvidenceTests(unittest.TestCase):
    def test_structures_report_and_evidence_refs(self):
        out=build_incident_record(BASE,purpose="incident_intake",tenant_ref="tenant-a")
        self.assertEqual(out["evidence_count"],1)
        self.assertEqual(out["review_status"],"human_review_required")
    def test_empty_evidence_allowed(self):
        out=build_incident_record({**BASE,"evidence_refs":[]},purpose="incident_intake",tenant_ref="t")
        self.assertEqual(out["evidence_count"],0)
    def test_duplicate_evidence_refs_rejected(self):
        r={**BASE,"evidence_refs":[BASE["evidence_refs"][0],BASE["evidence_refs"][0]]}
        with self.assertRaises(ValueError): build_incident_record(r,purpose="case_review",tenant_ref="t")
    def test_unsupported_incident_type_rejected(self):
        with self.assertRaises(ValueError): build_incident_record({**BASE,"incident_type":"criminal_case"},purpose="case_review",tenant_ref="t")
    def test_invalid_evidence_type_rejected(self):
        r={**BASE,"evidence_refs":[{"evidence_ref":"ev-02","evidence_type":"unknown_media"}]}
        with self.assertRaises(ValueError): build_incident_record(r,purpose="case_review",tenant_ref="t")
    def test_digest_format_checked(self):
        r={**BASE,"evidence_refs":[{"evidence_ref":"ev-02","evidence_type":"photo_ref","content_sha256":"bad"}]}
        with self.assertRaises(ValueError): build_incident_record(r,purpose="case_review",tenant_ref="t")
    def test_timezone_required(self):
        with self.assertRaises(ValueError): build_incident_record({**BASE,"reported_at":"2026-12-24T10:00:00"},purpose="incident_intake",tenant_ref="t")
    def test_tenant_context_required(self):
        with self.assertRaises(ValueError): build_incident_record(BASE,purpose="incident_intake",tenant_ref="")
    def test_purpose_allowlist(self):
        with self.assertRaises(ValueError): build_incident_record(BASE,purpose="dispatch",tenant_ref="t")
    def test_unknown_fields_rejected_in_evidence(self):
        r={**BASE,"evidence_refs":[{"evidence_ref":"ev-02","evidence_type":"photo_ref","person_name":"example"}]}
        with self.assertRaises(ValueError): build_incident_record(r,purpose="case_review",tenant_ref="t")
    def test_evidence_limit(self):
        refs=[{"evidence_ref":f"ev-{i}","evidence_type":"document_ref"} for i in range(101)]
        with self.assertRaises(ValueError): build_incident_record({**BASE,"evidence_refs":refs},purpose="case_review",tenant_ref="t")
    def test_source_digest_deterministic(self):
        a=build_incident_record(BASE,purpose="incident_intake",tenant_ref="t")
        b=build_incident_record(BASE,purpose="incident_intake",tenant_ref="t")
        self.assertEqual(a["source_record_sha256"],b["source_record_sha256"])

if __name__ == "__main__":
    unittest.main()
