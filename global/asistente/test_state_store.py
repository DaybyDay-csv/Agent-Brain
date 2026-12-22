import json
import os
import pathlib
import tempfile
import unittest

from state_store import open_state, reserve_run


class StateStoreTests(unittest.TestCase):
    def test_repository_state_rejected(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        with self.assertRaises(ValueError):
            open_state(root / ".local/test-state")

    def test_owner_only_permissions(self):
        with tempfile.TemporaryDirectory() as temporary:
            state = pathlib.Path(temporary) / "state"
            db = open_state(state)
            db.close()
            if os.name == "posix":
                self.assertEqual(state.stat().st_mode & 0o777, 0o700)
                self.assertEqual((state / "runtime.sqlite").stat().st_mode & 0o777, 0o600)
                state.chmod(0o755)
                with self.assertRaises(ValueError):
                    open_state(state)

    def test_legacy_abandoned_spend_gets_new_reservation_id(self):
        with tempfile.TemporaryDirectory() as temporary:
            db = open_state(pathlib.Path(temporary) / "state")
            db.execute("INSERT INTO runs VALUES ('2026-01-01-morning','abandoned',NULL)")
            db.execute("INSERT INTO spend VALUES ('2026-01-01-morning','2026-01',10)")
            db.commit()
            attempt, reservation = reserve_run(db, "2026-01-01-morning", True)
            self.assertEqual(attempt, 2)
            self.assertEqual(reservation, "2026-01-01-morning#2")
            db.close()

    def test_successful_run_is_immutable(self):
        with tempfile.TemporaryDirectory() as temporary:
            db = open_state(pathlib.Path(temporary) / "state")
            reserve_run(db, "2026-01-01-morning", False)
            report = json.dumps({"status": "simulated_human_review_required"})
            db.execute("UPDATE runs SET status='finished',report=?", (report,))
            db.commit()
            with self.assertRaises(ValueError):
                reserve_run(db, "2026-01-01-morning", True)
            db.close()


if __name__ == "__main__":
    unittest.main()
