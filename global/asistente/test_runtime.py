import unittest,tempfile,pathlib,subprocess,shutil,json,sys
class RuntimeTest(unittest.TestCase):
    def test_three_cycles(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=pathlib.Path(tmp)
            root=base/"repo"
            scripts=root/"global/asistente"
            scripts.mkdir(parents=True)
            for name in ("runtime","source_reader","evidence","external_sources"):
                shutil.copyfile(pathlib.Path(__file__).with_name(name+".py"),scripts/(name+".py"))
            (root/"index.jsonl").write_text(json.dumps({"id":"demo","name":"Demo","path":"brain/demo","status":"active"})+"\n")
            project=root/"brain/demo"
            (project/"log").mkdir(parents=True)
            for name in ("_index","OBJECTIVES","ROADMAP","COMMITMENTS","decisions","BLOCKERS","METRICS","OPERATIONS","BACKLOG"):
                (project/(name+".md")).write_text("Synthetic project")
            (project/"log/2026-01-01-test.md").write_text("Synthetic evidence")
            for name in ("CICLO","PORTFOLIO","CAPACITY","PRIORITIES","WAITING-FOR","FEEDBACK"):
                (root/"global"/(name+".md")).write_text("Synthetic")
            def git(*args):
                subprocess.run(["git","-C",str(root),*args],check=True,capture_output=True)
            git("init")
            git("add",".")
            git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-m","fixture")
            config=base/"config.json"
            config.write_text(json.dumps({"timezone":"UTC","permissions":{"paid_calls":False}}))
            def run(phase):
                return subprocess.run([sys.executable,str(scripts/"runtime.py"),phase,"--config",str(config),"--state",str(base/"state")],capture_output=True,text=True)
            for phase in ("morning","midday","evening"):
                result=run(phase)
                self.assertEqual(result.returncode,0,result.stderr)
                report=json.loads(result.stdout)
                self.assertEqual(report["phase"],phase)
                self.assertEqual(report["coverage"],"PARTIAL")
                self.assertEqual(report["projects"],["demo"])
                self.assertEqual(len(report["session_evidence"]),1)
            self.assertNotEqual(run("morning").returncode,0)
if __name__=="__main__": unittest.main()
