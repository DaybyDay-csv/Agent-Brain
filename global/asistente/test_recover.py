import sqlite3,unittest
from recover import abandon
class RecoveryTests(unittest.TestCase):
    def test_abandon_retains_spend(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE runs(id TEXT PRIMARY KEY,status TEXT,report TEXT)")
            db.execute("CREATE TABLE spend(id TEXT PRIMARY KEY,period TEXT,amount INTEGER)")
            db.execute("INSERT INTO runs VALUES ('demo','reserved',NULL)")
            db.execute("INSERT INTO spend VALUES ('demo','2026-01',10)")
            db.commit()
            abandon(db,"demo")
            self.assertEqual(db.execute("SELECT status FROM runs").fetchone()[0],"abandoned")
            self.assertEqual(db.execute("SELECT amount FROM spend").fetchone()[0],10)
            with self.assertRaises(ValueError): abandon(db,"demo")
if __name__=="__main__": unittest.main()
