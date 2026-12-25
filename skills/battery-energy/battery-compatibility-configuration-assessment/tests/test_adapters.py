import unittest
from src.adapters import requirements_from_document

class CompatibilityAdapterTests(unittest.TestCase):
    def setUp(self):
        self.doc = {"source_ref":"OEM-DOC-1","source_revision":"rev-2","requirements":[{"attribute":"chemistry","operator":"equals","expected_value":"LFP","unit":"text"}]}
        self.permission = {"authorised":True,"permitted_purposes":["battery_compatibility_assessment"],"authority_ref":"AUTH-1"}

    def test_maps_source_provenance(self):
        row=requirements_from_document(self.doc,self.permission)[0]
        self.assertEqual(row["source_ref"],"OEM-DOC-1#rev-2")
        self.assertEqual(row["authority_ref"],"AUTH-1")

    def test_rejects_missing_authority(self):
        with self.assertRaises(PermissionError): requirements_from_document(self.doc,{"authorised":False})

    def test_rejects_wrong_purpose(self):
        p=dict(self.permission,permitted_purposes=["analytics"])
        with self.assertRaises(PermissionError): requirements_from_document(self.doc,p)

    def test_rejects_missing_source_revision(self):
        d=dict(self.doc); d.pop("source_revision")
        with self.assertRaises(ValueError): requirements_from_document(d,self.permission)

if __name__ == "__main__": unittest.main()
