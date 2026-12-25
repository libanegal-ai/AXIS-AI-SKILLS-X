import unittest
from src.adapters import events_from_csv

class ServiceAdapterTests(unittest.TestCase):
    def setUp(self):
        self.permission={"authorised":True,"permitted_purposes":["battery_service_lifecycle_records"],"authority_ref":"AUTH-3"}
        self.csv=("event_ref,event_type,occurred_at,recorded_at,source_ref,provider_ref,description,component_ref,evidence_refs\n"
                  "EV-1,maintenance,2026-01-01T10:00:00Z,2026-01-01T11:00:00Z,SRC-1,SHOP-1,Inspection,PACK-1,DOC-1;DOC-2\n")

    def test_imports_authorised_row(self):
        row=events_from_csv(self.csv,self.permission)[0]
        self.assertEqual(row["event_ref"],"EV-1")
        self.assertEqual(row["evidence_refs"],["DOC-1","DOC-2"])
        self.assertEqual(row["authority_ref"],"AUTH-3")

    def test_rejects_without_authority(self):
        with self.assertRaises(PermissionError): events_from_csv(self.csv,{"authorised":False})

    def test_rejects_personal_or_unknown_columns(self):
        csv=self.csv.replace("description,component_ref","description,customer_email,component_ref")
        csv=csv.replace("Inspection,PACK-1","Inspection,a@example.test,PACK-1")
        with self.assertRaises(ValueError): events_from_csv(csv,self.permission)

    def test_rejects_missing_required_header(self):
        with self.assertRaises(ValueError): events_from_csv("event_ref,description\nEV-1,test\n",self.permission)

if __name__ == "__main__": unittest.main()
