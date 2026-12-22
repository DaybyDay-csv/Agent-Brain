from __future__ import annotations

import concurrent.futures
import contextlib
import datetime as dt
import json
import os
import pathlib
import sqlite3
import tempfile
import unittest
from unittest import mock

import fixture
import runtime
from provider import simulate
from state_store import open_state, reserve_run


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = pathlib.Path(self.temporary.name)
        self.root = fixture.make_repository(self.base)
        self.config = fixture.configuration(self.base)
        self.state = self.base / "state"

    def tearDown(self):
        self.temporary.cleanup()

    def test_three_cycles_simulated(self):
        for phase in ("morning", "midday", "evening"):
            result = fixture.run_cycle(
                self.root, self.config, self.state, phase, "--now", "2026-01-01T12:00:00+00:00"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["coverage"], "COMPLETE", report)
            contract = json.loads((fixture.SOURCE / "contracts.json").read_text())
            self.assertLessEqual(set(contract["contracts"]["review"]["required"]), set(report))
            self.assertEqual(report["status"], "simulated_human_review_required")
            self.assertEqual(report["projects"], ["demo", "ops"])
            self.assertTrue(report["draft"]["simulated"])
            self.assertEqual(len(report["draft"]["report"]["facts"]), 2)
            self.assertEqual(len(report["session_evidence"]), 2)
        duplicate = fixture.run_cycle(
            self.root, self.config, self.state, "morning", "--now", "2026-01-01T12:00:00+00:00"
        )
        self.assertNotEqual(duplicate.returncode, 0)
        with contextlib.closing(sqlite3.connect(self.state / "runtime.sqlite")) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM runs").fetchone()[0], 3)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM spend").fetchone()[0], 0)

    def test_basic_mode_has_no_fake_draft(self):
        fixture.update_config(self.config, model={"provider": None})
        result = fixture.run_cycle(
            self.root, self.config, self.state, "morning", "--now", "2026-01-01T07:00:00+00:00"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "basic")
        self.assertNotIn("draft", report)
        self.assertEqual(report["coverage"], "COMPLETE")

    def test_missing_source_is_partial(self):
        (self.root / "brain/demo/OBJECTIVES.md").unlink()
        fixture.commit(self.root, "Remove synthetic source")
        result = fixture.run_cycle(
            self.root, self.config, self.state, "evening", "--now", "2026-01-01T22:00:00+00:00"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["coverage"], "PARTIAL")
        self.assertIn("brain/demo/OBJECTIVES.md", report["missing"])

    def test_concurrent_same_review_has_one_winner(self):
        def invoke():
            return fixture.run_cycle(
                self.root, self.config, self.state, "morning", "--now", "2026-01-01T07:00:00+00:00"
            )

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: invoke(), range(2)))
        self.assertEqual(
            sorted(result.returncode for result in results),
            [0, 2],
            [(result.stdout, result.stderr) for result in results],
        )
        with contextlib.closing(sqlite3.connect(self.state / "runtime.sqlite")) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM runs").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM run_attempts").fetchone()[0], 1)

    def test_interrupted_run_recovers_and_retries_with_spend_retained(self):
        review_id = "2026-01-01-morning"
        db = open_state(self.state)
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT INTO runs VALUES (?, 'reserved', NULL)", (review_id,))
        db.execute("INSERT INTO run_attempts VALUES (?,1,'reserved',?,NULL)", (review_id, review_id))
        db.execute("INSERT INTO spend VALUES (?, '2026-01', 25)", (review_id,))
        db.execute("INSERT INTO spend_details VALUES (?,25,NULL,'uncertain',NULL)", (review_id,))
        db.commit()
        db.close()
        recovered = fixture.run(
            self.root / "global/asistente/recover.py",
            "--state",
            str(self.state),
            "--review",
            review_id,
            "--confirm-workers-stopped",
        )
        self.assertEqual(recovered.returncode, 0, recovered.stderr)
        unresolved = fixture.run(
            self.root / "global/asistente/resolve_spend.py",
            "--state",
            str(self.state),
            "--reservation",
            review_id,
            "--actual-minor",
            "25",
        )
        self.assertNotEqual(unresolved.returncode, 0)
        resolved = fixture.run(
            self.root / "global/asistente/resolve_spend.py",
            "--state",
            str(self.state),
            "--reservation",
            review_id,
            "--actual-minor",
            "25",
            "--confirm-workers-stopped",
            "--confirm-provider-reconciled",
        )
        self.assertEqual(resolved.returncode, 0, resolved.stderr)
        retried = fixture.run_cycle(
            self.root,
            self.config,
            self.state,
            "morning",
            "--now",
            "2026-01-01T08:00:00+00:00",
            "--retry",
        )
        self.assertEqual(retried.returncode, 0, retried.stderr)
        self.assertEqual(json.loads(retried.stdout)["attempt"], 2)
        with contextlib.closing(sqlite3.connect(self.state / "runtime.sqlite")) as db:
            self.assertEqual(db.execute("SELECT amount FROM spend WHERE id=?", (review_id,)).fetchone()[0], 25)
            self.assertEqual(
                db.execute("SELECT status FROM run_attempts ORDER BY attempt").fetchall(),
                [("abandoned",), ("finished",)],
            )

    def test_budget_block_can_be_retried_after_configuration_change(self):
        self.config = fixture.configuration(self.base, "openai_compatible")
        fixture.update_config(
            self.config,
            permissions={"paid_calls": True},
            budget={"monthly_limit_minor": 0},
        )
        blocked = fixture.run_cycle(
            self.root, self.config, self.state, "morning", "--now", "2026-01-01T07:00:00+00:00"
        )
        self.assertEqual(blocked.returncode, 0, blocked.stderr)
        self.assertEqual(json.loads(blocked.stdout)["status"], "budget_blocked")
        fixture.update_config(self.config, model={"provider": "simulated"}, permissions={"paid_calls": False})
        retried = fixture.run_cycle(
            self.root,
            self.config,
            self.state,
            "morning",
            "--now",
            "2026-01-01T07:00:00+00:00",
            "--retry",
        )
        self.assertEqual(retried.returncode, 0, retried.stderr)
        self.assertEqual(json.loads(retried.stdout)["attempt"], 2)

    def test_successful_review_cannot_be_retried(self):
        args = ("--now", "2026-01-01T07:00:00+00:00")
        first = fixture.run_cycle(self.root, self.config, self.state, "morning", *args)
        self.assertEqual(first.returncode, 0, first.stderr)
        second = fixture.run_cycle(self.root, self.config, self.state, "morning", *args, "--retry")
        self.assertNotEqual(second.returncode, 0)

    def test_paid_adapter_reconciles_actual_usage(self):
        self.config = fixture.configuration(self.base, "openai_compatible")
        fixture.update_config(
            self.config,
            permissions={"paid_calls": True},
            budget={
                "verified_price_table": {
                    "model": "synthetic-model",
                    "currency": "TEST",
                    "valid_until": "2099-01-01",
                    "input_minor_per_million": 1000,
                    "output_minor_per_million": 1000,
                }
            },
        )
        config = json.loads(self.config.read_text())
        review_id = "2026-01-01-morning"

        def response(model, key, prompt, payload):
            data = json.loads(payload)
            return simulate(review_id, data["context"]["projects"], data["session_catalog"]), {"input": 10, "output": 1}

        db = open_state(self.state)
        attempt, reservation = reserve_run(db, review_id, False)
        with mock.patch.dict(os.environ, {"BRAIN_MODEL_API_KEY": "synthetic-not-a-secret"}), mock.patch(
            "runtime.call_openai_compatible", side_effect=response
        ):
            report = runtime.execute_review(
                db,
                self.root,
                "morning",
                config,
                dt.datetime(2026, 1, 1, 7, tzinfo=dt.timezone.utc),
                review_id,
                attempt,
                reservation,
            )
        self.assertEqual(report["status"], "reference_checked_human_review_required", report)
        self.assertLess(report["spend"]["actual_minor"], report["spend"]["reserved_minor"])
        with db:
            row = db.execute("SELECT amount FROM spend WHERE id=?", (reservation,)).fetchone()
            self.assertEqual(row[0], report["spend"]["actual_minor"])
            self.assertEqual(
                db.execute("SELECT status FROM spend_details WHERE reservation_id=?", (reservation,)).fetchone()[0],
                "reconciled",
            )
        db.close()

    def test_model_failure_retains_uncertain_reservation(self):
        self.config = fixture.configuration(self.base, "openai_compatible")
        fixture.update_config(
            self.config,
            permissions={"paid_calls": True},
        )
        config = json.loads(self.config.read_text())
        review_id = "2026-01-01-morning"
        db = open_state(self.state)
        attempt, reservation = reserve_run(db, review_id, False)
        with mock.patch.dict(os.environ, {"BRAIN_MODEL_API_KEY": "synthetic-not-a-secret"}), mock.patch(
            "runtime.call_openai_compatible", side_effect=RuntimeError("synthetic failure")
        ):
            report = runtime.execute_review(
                db,
                self.root,
                "morning",
                config,
                dt.datetime(2026, 1, 1, 7, tzinfo=dt.timezone.utc),
                review_id,
                attempt,
                reservation,
            )
        self.assertEqual(report["status"], "model_failed_reservation_retained")
        amount = db.execute("SELECT amount FROM spend WHERE id=?", (reservation,)).fetchone()[0]
        self.assertGreater(amount, 0)
        self.assertEqual(
            db.execute("SELECT status FROM spend_details WHERE reservation_id=?", (reservation,)).fetchone()[0],
            "uncertain",
        )
        with self.assertRaises(ValueError):
            runtime.reserve_budget(db, "another-paid-call", "2026-01", 1, 100_000)
        db.close()

    def test_concurrent_budget_reservations_do_not_exceed_limit(self):
        def reserve(identifier):
            db = open_state(self.state)
            try:
                return runtime.reserve_budget(db, identifier, "2026-01", 60, 100)
            finally:
                db.close()

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(reserve, ("a", "b")))
        self.assertEqual(sorted(results), [False, True])
        db = open_state(self.state, create=False)
        self.assertEqual(db.execute("SELECT SUM(amount) FROM spend").fetchone()[0], 60)
        db.close()

    def test_paid_provider_requires_explicit_permission(self):
        self.config = fixture.configuration(self.base, "openai_compatible")
        result = fixture.run_cycle(
            self.root, self.config, self.state, "morning", "--now", "2026-01-01T07:00:00+00:00"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "paid_calls_disabled")
        with contextlib.closing(sqlite3.connect(self.state / "runtime.sqlite")) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM spend").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
