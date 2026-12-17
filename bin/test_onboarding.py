import unittest,tempfile,pathlib,subprocess,shutil,json,sys
class OnboardingTests(unittest.TestCase):
    def test_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp)
            (root/"bin").mkdir()
            source=pathlib.Path(__file__).resolve().parent
            for name in ("new-project.py","doctor.py"):
                shutil.copyfile(source/name,root/"bin"/name)
            shutil.copytree(source.parent/"brain/_template",root/"brain/_template")
            (root/"index.jsonl").write_text("")
            def git(*args):
                subprocess.run(["git","-C",tmp,*args],check=True,capture_output=True)
            git("init")
            git("add",".")
            git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-m","fixture")
            def run(*args):
                return subprocess.run([sys.executable,str(root/"bin/new-project.py"),*args],capture_output=True,text=True)
            self.assertNotEqual(run("demo","Demo").returncode,0)
            self.assertNotEqual(run("../escape","Demo","--confirm-private").returncode,0)
            result=run("demo","Demo","--confirm-private")
            self.assertEqual(result.returncode,0,result.stderr)
            entry=json.loads((root/"index.jsonl").read_text())
            self.assertEqual(entry["status"],"proposed")
            self.assertTrue((root/"brain/demo/_index.md").exists())
            self.assertNotEqual(run("demo","Demo","--confirm-private").returncode,0)
            result=subprocess.run([sys.executable,str(root/"bin/doctor.py")],capture_output=True,text=True)
            self.assertTrue(json.loads(result.stdout)["checks"]["registry"])
if __name__=="__main__": unittest.main()
