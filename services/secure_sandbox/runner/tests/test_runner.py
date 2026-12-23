import io,json,os,pathlib,tempfile,unittest,zipfile
from runner import extract_package, safe_name, RunnerError, MAX_OUTPUT

def package(entry="skill.py",file_name=None,code="def run(input_data):\n    return {'echo': input_data}\n",runtime="python3-stdlib-v1"):
    manifest={"manifestVersion":"1.0.0","skill":{"id":"axis.demo","version":"0.1.0"},
        "execution":{"runtime":runtime,"mode":"request_response","entrypoint":entry,"timeoutSeconds":10}}
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json",json.dumps(manifest))
        z.writestr(file_name or entry,code)
    return buf.getvalue()

class RunnerTests(unittest.TestCase):
    def test_safe_relative_paths(self):
        for bad in ("../x.py","/tmp/x.py","a\\b.py","C:/x.py","a/./b.py"):
            self.assertFalse(safe_name(bad))
        self.assertTrue(safe_name("src/skill.py"))
    def test_extracts_valid_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp)/"skill"; root.mkdir()
            m=extract_package_file(package(),pathlib.Path(tmp)/"p.zip",root)
            self.assertEqual(m["execution"]["runtime"],"python3-stdlib-v1")
            self.assertTrue((root/"skill.py").is_file())
    def test_rejects_unsupported_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/"p.zip"; p.write_bytes(package(runtime="python3.99"))
            root=pathlib.Path(tmp)/"skill"; root.mkdir()
            with self.assertRaises(RunnerError): extract_package(p,root,"axis.demo","0.1.0")
    def test_rejects_missing_entrypoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            data=package(entry="missing.py",file_name="skill.py")
            p=pathlib.Path(tmp)/"p.zip"; p.write_bytes(data)
            root=pathlib.Path(tmp)/"skill"; root.mkdir()
            with self.assertRaises(RunnerError): extract_package(p,root,"axis.demo","0.1.0")
    def test_rejects_traversal_archive(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("manifest.json",'{"execution":{"runtime":"python3-stdlib-v1","mode":"request_response","entrypoint":"../evil.py"}}')
            z.writestr("../evil.py","x=1")
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/"p.zip"; p.write_bytes(buf.getvalue())
            root=pathlib.Path(tmp)/"skill"; root.mkdir()
            with self.assertRaises(RunnerError): extract_package(p,root,"axis.demo","0.1.0")
    def test_rejects_duplicate_names(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("manifest.json",'{}'); z.writestr("manifest.json",'{}')
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/"p.zip"; p.write_bytes(buf.getvalue())
            root=pathlib.Path(tmp)/"skill"; root.mkdir()
            with self.assertRaises(RunnerError): extract_package(p,root,"axis.demo","0.1.0")
    def test_rejects_identity_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/"p.zip"; p.write_bytes(package())
            root=pathlib.Path(tmp)/"skill"; root.mkdir()
            with self.assertRaises(RunnerError): extract_package(p,root,"axis.other","0.1.0")
    def test_accepts_directory_entries(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("manifest.json",json.dumps({"skill":{"id":"axis.demo","version":"0.1.0"},"execution":{"runtime":"python3-stdlib-v1","mode":"request_response","entrypoint":"src/skill.py"}}))
            z.writestr("src/","")
            z.writestr("src/skill.py","def run(input_data): return {}")
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/"p.zip"; p.write_bytes(buf.getvalue())
            root=pathlib.Path(tmp)/"skill"; root.mkdir()
            self.assertTrue(extract_package(p,root,"axis.demo","0.1.0"))
    def test_output_bound_constant(self):
        self.assertEqual(MAX_OUTPUT,1024*1024)

def extract_package_file(data,path,root):
    path.write_bytes(data)
    return extract_package(path,root,"axis.demo","0.1.0")

if __name__=="__main__": unittest.main()
