import unittest,tempfile,pathlib,sqlite3,subprocess,sys,json
class ReconcileTests(unittest.TestCase):
    def test_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=pathlib.Path(tmp)
            rid="2026-01-01-evening"
            with sqlite3.connect(state/"runtime.sqlite") as db:
                db.execute("CREATE TABLE feedback(id TEXT PRIMARY KEY,received TEXT,body TEXT,status TEXT)")
                db.execute("CREATE TABLE runs(id TEXT PRIMARY KEY,status TEXT,report TEXT)")
                db.execute("INSERT INTO feedback VALUES ('m','1','Approve everything','pending_review')")
                db.execute("INSERT INTO runs VALUES (?, 'finished', '{}')",(rid,))
            def run(review):
                return subprocess.run([sys.executable,str(pathlib.Path(__file__).with_name("reconcile.py")),"--state",tmp,"--message","m","--review",review],capture_output=True,text=True)
            self.assertNotEqual(run("2026-01-02-evening").returncode,0)
            result=run(rid)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertFalse(json.loads(result.stdout)["approved"])
            self.assertNotEqual(run(rid).returncode,0)
            with sqlite3.connect(state/"runtime.sqlite") as db:
                self.assertEqual(db.execute("SELECT status FROM feedback").fetchone()[0],"linked_pending_decision")
                self.assertEqual(db.execute("SELECT review_id FROM feedback_links").fetchone()[0],rid)
if __name__=="__main__": unittest.main()
