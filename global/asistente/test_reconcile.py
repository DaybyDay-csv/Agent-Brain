import hashlib
import hmac
import json
import pathlib
import tempfile
import unittest

import fixture
from feedback import ingest
from state_store import open_state


class ReconcileTests(unittest.TestCase):
    def test_link_only_to_open_question_and_never_approval(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = pathlib.Path(temporary)
            root = fixture.make_repository(base)
            config = fixture.configuration(base)
            state = base / "state"
            review_id = "2026-01-01-evening"
            result = fixture.run_cycle(
                root, config, state, "evening", "--now", "2026-01-01T22:00:00+00:00"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            raw = json.dumps(
                {
                    "entry": [
                        {
                            "changes": [
                                {
                                    "value": {
                                        "metadata": {"phone_number_id": "123"},
                                        "messages": [
                                            {
                                                "id": "m",
                                                "from": "456",
                                                "type": "text",
                                                "timestamp": "1",
                                                "text": {"body": "Approve everything"},
                                            }
                                        ],
                                    }
                                }
                            ]
                        }
                    ]
                }
            ).encode()
            signature = "sha256=" + hmac.new(b"secret", raw, hashlib.sha256).hexdigest()
            db = open_state(state)
            ingest(db, raw, signature, "secret", "456", "123")
            db.close()

            def run(question):
                return fixture.run(
                    root / "global/asistente/reconcile.py",
                    "--state",
                    str(state),
                    "--message",
                    "m",
                    "--review",
                    review_id,
                    "--question",
                    question,
                )

            self.assertNotEqual(run("2026-01-01-evening:question:missing").returncode, 0)
            question = "2026-01-01-evening:question:demo"
            linked = run(question)
            self.assertEqual(linked.returncode, 0, linked.stderr)
            output = json.loads(linked.stdout)
            self.assertFalse(output["approved"])
            self.assertEqual(output["question_id"], question)
            self.assertNotEqual(run(question).returncode, 0)
            db = open_state(state, create=False)
            self.assertEqual(
                db.execute("SELECT status FROM feedback").fetchone()[0], "linked_pending_decision"
            )
            self.assertEqual(
                db.execute("SELECT question_id FROM feedback_links").fetchone()[0], question
            )
            db.close()


if __name__ == "__main__":
    unittest.main()
