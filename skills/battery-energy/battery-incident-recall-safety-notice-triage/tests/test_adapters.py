import unittest
from src.adapters import normalise_notice_rows

class RecallAdapterTests(unittest.TestCase):
    def setUp(self):
        self.rows=[{"notice_ref":"R-1","notice_type":"recall","published_at":"2026-01-01T00:00:00Z","summary":"Public notice","affected_identifiers":["MODEL-1"],"victim_name":"SHOULD_NOT_BE_IMPORTED"}]
        self.source={"issuer_name":"Regulator","source_ref":"https://official.example/notice/R-1","jurisdiction":"US","retrieved_at":"2026-01-02T00:00:00Z","coverage_note":"US public recall notices only"}
        self.permission={"authorised":True,"permitted_purposes":["battery_recall_notice_triage"],"authority_ref":"AUTH-2"}

    def test_maps_notice_and_omits_unapproved_fields(self):
        row=normalise_notice_rows(self.rows,self.source,self.permission)[0]
        self.assertEqual(row["issuer_name"],"Regulator")
        self.assertNotIn("victim_name",row)
        self.assertEqual(row["jurisdiction"],"US")

    def test_rejects_unapproved_ingestion(self):
        with self.assertRaises(PermissionError): normalise_notice_rows(self.rows,self.source,{"authorised":False})

    def test_requires_coverage_disclosure(self):
        source=dict(self.source); source.pop("coverage_note")
        with self.assertRaises(ValueError): normalise_notice_rows(self.rows,source,self.permission)

    def test_rejects_unknown_jurisdiction(self):
        source=dict(self.source,jurisdiction="GLOBAL")
        with self.assertRaises(ValueError): normalise_notice_rows(self.rows,source,self.permission)

if __name__ == "__main__": unittest.main()
