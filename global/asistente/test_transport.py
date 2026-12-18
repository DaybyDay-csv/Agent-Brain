import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

import fixture
import transport
from state_store import open_state


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = pathlib.Path(self.temporary.name)
        self.root = fixture.make_repository(self.base)
        self.config = fixture.configuration(self.base)
        self.state = self.base / "state"
        self.review = "2026-01-01-morning"
        result = fixture.run_cycle(
            self.root, self.config, self.state, "morning", "--now", "2026-01-01T07:00:00+00:00"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        fixture.update_config(
            self.config,
            permissions={"send_messages": True},
            transport={"provider": "whatsapp", "enabled": True},
        )
        self.environment = {
            "BRAIN_SEND_ENABLED": "true",
            "BRAIN_WA_PHONE_ID": "123456789",
            "BRAIN_WA_RECIPIENT": "34123456789",
            "BRAIN_WA_GRAPH_VERSION": "v99.0",
            "BRAIN_WA_TEMPLATE": "synthetic_review",
            "BRAIN_WA_LANGUAGE": "en_US",
            "BRAIN_WA_TOKEN": "synthetic-not-a-secret",
        }

    def tearDown(self):
        self.temporary.cleanup()

    def arguments(self):
        return [
            "transport.py",
            "--state",
            str(self.state),
            "--config",
            str(self.config),
            "--review",
            self.review,
            "--approve",
            self.review,
        ]

    def test_mocked_acceptance_is_not_delivery_confirmation(self):
        with mock.patch.dict(os.environ, self.environment), mock.patch.object(sys, "argv", self.arguments()), mock.patch(
            "transport.request_json", return_value={"messages": [{"id": "synthetic-provider-id"}]}
        ) as request:
            self.assertEqual(transport.main(), 0)
        request.assert_called_once()
        db = open_state(self.state, create=False)
        self.assertEqual(
            db.execute("SELECT status,provider_id FROM deliveries").fetchone(),
            ("accepted", "synthetic-provider-id"),
        )
        db.close()
        with mock.patch.dict(os.environ, self.environment), mock.patch.object(sys, "argv", self.arguments()), mock.patch(
            "transport.request_json"
        ) as duplicate_request, self.assertRaises(SystemExit):
            transport.main()
        duplicate_request.assert_not_called()

    def test_uncertain_delivery_is_not_retried(self):
        with mock.patch.dict(os.environ, self.environment), mock.patch.object(sys, "argv", self.arguments()), mock.patch(
            "transport.request_json", side_effect=RuntimeError("synthetic timeout")
        ), self.assertRaises(SystemExit):
            transport.main()
        db = open_state(self.state, create=False)
        self.assertEqual(db.execute("SELECT status FROM deliveries").fetchone()[0], "uncertain")
        db.close()
        with mock.patch.dict(os.environ, self.environment), mock.patch.object(sys, "argv", self.arguments()), mock.patch(
            "transport.request_json"
        ) as retry, self.assertRaises(SystemExit):
            transport.main()
        retry.assert_not_called()

    def test_permission_gate_blocks_before_provider(self):
        fixture.update_config(self.config, permissions={"send_messages": False})
        with mock.patch.dict(os.environ, self.environment), mock.patch.object(sys, "argv", self.arguments()), mock.patch(
            "transport.request_json"
        ) as request, self.assertRaises(SystemExit):
            transport.main()
        request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
