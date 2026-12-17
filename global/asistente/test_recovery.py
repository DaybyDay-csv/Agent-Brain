"""Regression tests for conservative recovery; no provider or network calls."""
import datetime as dt
import json
import pathlib
import sqlite3
import subprocess
import sys
import tempfile
import unittest

RUNTIME = pathlib.Path(__file__).with_name("runtime.py")

class RecoveryTests(unittest.TestCase):
    def test_recovery_retains_budget_and_prevents_replay(self):
        for amount in (None, 17):
            with self.subTest(amount=amount), tempfile.TemporaryDirectory() as tmp:
                root = pathlib.Path(tmp)
                state = root / "state"
                state.mkdir(mode=0o700)
                cfg = root / "config.json"
                cfg.write_text(json.dumps({"timezone": "UTC", "permissions": {"paid_calls": False}}))
                rid = dt.datetime.now(dt.timezone.utc).date().isoformat() + "-morning"
                path = state / "runtime.sqlite"
                with sqlite3.connect(path) as db:
                    db.execute("CREATE TABLE runs(id TEXT PRIMARY KEY,status TEXT,report TEXT)")
                    db.execute("CREATE TABLE spend(id TEXT PRIMARY KEY,period TEXT,amount INTEGER)")
                    db.execute("INSERT INTO runs VALUES (?, 'reserved', NULL)", (rid,))
                    if amount is not None:
                        db.execute("INSERT INTO spend VALUES (?,?,?)", (rid, rid[:7], amount))
                path.chmod(0o600)
                cmd = [sys.executable, str(RUNTIME), "morning", "--config", str(cfg), "--state", str(state)]
                result = subprocess.run(cmd + ["--recover-interrupted"], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["coverage"], "PARTIAL")
                self.assertEqual(report["reserved_minor"], amount or 0)
                self.assertEqual(report["status"], "interrupted_reservation_retained")
                for args in (cmd, cmd + ["--recover-interrupted"]):
                    self.assertNotEqual(subprocess.run(args, capture_output=True).returncode, 0)
                with sqlite3.connect(path) as db:
                    self.assertEqual(db.execute("SELECT status FROM runs WHERE id=?", (rid,)).fetchone(), ("finished",))
                    self.assertEqual(db.execute("SELECT amount FROM spend WHERE id=?", (rid,)).fetchone(), None if amount is None else (amount,))

if __name__ == "__main__":
    unittest.main()
