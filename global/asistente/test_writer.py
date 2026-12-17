import unittest,tempfile,pathlib,subprocess,shutil,json,sys
class WriterTests(unittest.TestCase):
    def test_writer_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=pathlib.Path(tmp)
            root=base/"repo"
            scripts=root/"global/asistente"
            scripts.mkdir(parents=True)
            (root/"global/DAILY").mkdir()
            (root/"global/DAILY/README.md").write_text("Synthetic")
            shutil.copyfile(pathlib.Path(__file__).with_name("writer.py"),scripts/"writer.py")
            def git(*args):
                return subprocess.check_output(["git","-C",str(root),*args],text=True).strip()
            git("init")
            git("add",".")
            git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-m","fixture")
            sha=git("rev-parse","HEAD")
            rid="2026-01-01-evening"
            proposal=base/"proposal.json"
            data={"review_id":rid,"brain_sha":sha,"coverage":"VERIFIED","approved_markdown":"Synthetic approved review"}
            def run(approval=rid,**changes):
                proposal.write_text(json.dumps(dict(data,**changes)))
                return subprocess.run([sys.executable,str(scripts/"writer.py"),str(proposal),"--approve",approval],capture_output=True,text=True)
            target=root/"global/DAILY/2026-01-01.md"
            for result in (run("wrong"),run(coverage="PARTIAL"),run(brain_sha="wrong")):
                self.assertNotEqual(result.returncode,0)
                self.assertFalse(target.exists())
            result=run()
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(target.read_text(),"Synthetic approved review\n")
            self.assertEqual(git("rev-parse","HEAD"),sha)
            self.assertNotEqual(run().returncode,0)
            self.assertEqual(target.read_text(),"Synthetic approved review\n")
if __name__=="__main__": unittest.main()
