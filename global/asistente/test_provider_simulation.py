"""Synthetic integration checks; no network, real credentials or paid calls."""
import datetime as dt
import io
import json
import os
import pathlib
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
import runtime

class ProviderSimulationTests(unittest.TestCase):
    def test_budget_and_provider(self):
        for limit, fail in ((0, False), (100, False), (100, True)):
            with self.subTest(limit=limit, fail=fail), tempfile.TemporaryDirectory() as tmp:
                root = pathlib.Path(tmp)
                cfg = root / "config.json"
                state = root / "state"
                cfg.write_text(json.dumps({
                    "timezone": "UTC", "permissions": {"paid_calls": True},
                    "model": {"routine": "fixture", "endpoint": "https://fixture.invalid/v1",
                              "allowed_hosts": ["fixture.invalid"], "overhead_tokens": 0,
                              "max_input_tokens": 10000000, "max_output_tokens": 100},
                    "budget": {"currency": "TEST", "monthly_limit_minor": limit,
                               "verified_price_table": {"model": "fixture", "currency": "TEST",
                               "valid_until": "9999-12-31", "input_minor_per_million": 1,
                               "output_minor_per_million": 1}}
                }))
                draft = {"facts": [], "recommendations": [], "questions": []}
                payload = json.dumps({"choices": [{"message": {"content": json.dumps(draft)}}]}).encode()
                args = ["runtime.py", "morning", "--config", str(cfg), "--state", str(state)]
                out = io.StringIO()
                old_mask = os.umask(0o077)
                try:
                    with patch("sys.argv", args), patch.dict(os.environ, {"BRAIN_MODEL_API_KEY": "synthetic-only"}), patch.object(runtime.urllib.request, "build_opener") as opener, redirect_stdout(out):
                        if fail:
                            opener.return_value.open.side_effect = OSError("fixture failure")
                        else:
                            opener.return_value.open.return_value.__enter__.return_value.read.return_value = payload
                        runtime.main()
                        self.assertEqual(opener.call_count, int(limit > 0))
                    report = json.loads(out.getvalue())
                    expected = "budget_blocked" if not limit else ("model_failed_reservation_retained" if fail else "reference_checked_human_review_required")
                    self.assertEqual(report["status"], expected)
                    with sqlite3.connect(state / "runtime.sqlite") as db:
                        self.assertEqual(db.execute("SELECT COUNT(*) FROM spend").fetchone()[0], int(limit > 0))
                        self.assertEqual(db.execute("SELECT status FROM runs").fetchone()[0], "finished")
                finally:
                    os.umask(old_mask)
