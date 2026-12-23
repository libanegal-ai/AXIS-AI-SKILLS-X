import json,os,pathlib,subprocess,sys,tempfile,unittest
WORKER=pathlib.Path(__file__).parents[1]/"worker.py"

class WorkerTests(unittest.TestCase):
    def run_worker(self,source,payload='{"x":7}'):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp)
            (root/"skill.py").write_text(source,encoding="utf-8")
            env={"PATH":os.environ.get("PATH",""),"PYTHONIOENCODING":"utf-8",
                 "PYTHONDONTWRITEBYTECODE":"1"}
            return subprocess.run([sys.executable,"-I","-S",str(WORKER),
                str(root),"skill.py"],input=payload,text=True,encoding="utf-8",
                stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=5)
    def test_worker_returns_json_object(self):
        result=self.run_worker("def run(input_data):\n    return {'answer': input_data['x'] * 2}\n")
        self.assertEqual(result.returncode,0)
        self.assertEqual(json.loads(result.stdout),{"answer":14})
    def test_skill_prints_do_not_pollute_protocol_stdout(self):
        result=self.run_worker("def run(input_data):\n    print('diagnostic')\n    return {'ok': True}\n")
        self.assertEqual(result.returncode,0)
        self.assertEqual(json.loads(result.stdout),{"ok":True})
        self.assertIn("diagnostic",result.stderr)
    def test_non_object_output_is_rejected(self):
        result=self.run_worker("def run(input_data):\n    return ['not','an','object']\n")
        self.assertNotEqual(result.returncode,0)
    def test_missing_run_function_is_rejected(self):
        result=self.run_worker("VALUE = 42\n")
        self.assertNotEqual(result.returncode,0)
    def test_entrypoint_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            result=subprocess.run([sys.executable,"-I","-S",str(WORKER),
                tmp,"../outside.py"],input="{}",text=True,stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,timeout=5)
            self.assertNotEqual(result.returncode,0)
if __name__=="__main__": unittest.main()
