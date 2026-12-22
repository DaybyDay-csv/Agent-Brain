import contextlib
import sqlite3
import unittest

from recover import abandon
from state_store import initialize


class RecoveryTests(unittest.TestCase):
    def test_abandon_retains_spend_and_marks_attempt(self):
        with contextlib.closing(sqlite3.connect(":memory:")) as db:
            initialize(db)
            db.execute("INSERT INTO runs VALUES ('demo','reserved',NULL)")
            db.execute("INSERT INTO run_attempts VALUES ('demo',1,'reserved','demo',NULL)")
            db.execute("INSERT INTO spend VALUES ('demo','2026-01',10)")
            db.commit()
            abandon(db, "demo")
            self.assertEqual(db.execute("SELECT status FROM runs").fetchone()[0], "abandoned")
            self.assertEqual(db.execute("SELECT status FROM run_attempts").fetchone()[0], "abandoned")
            self.assertEqual(db.execute("SELECT amount FROM spend").fetchone()[0], 10)
            with self.assertRaises(ValueError):
                abandon(db, "demo")

    def test_finished_run_cannot_be_abandoned(self):
        with contextlib.closing(sqlite3.connect(":memory:")) as db:
            initialize(db)
            db.execute("INSERT INTO runs VALUES ('demo','finished','{}')")
            db.commit()
            with self.assertRaises(ValueError):
                abandon(db, "demo")


if __name__ == "__main__":
    unittest.main()
