import hashlib
import hmac
import json
import sqlite3
import unittest

from feedback import ingest


class FeedbackTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.raw = json.dumps(
            {
                "entry": [
                    {
                        "changes": [
                            {
                                "value": {
                                    "metadata": {"phone_number_id": "123"},
                                    "messages": [
                                        {
                                            "id": "test",
                                            "from": "456",
                                            "type": "text",
                                            "timestamp": "1",
                                            "text": {"body": "Synthetic feedback"},
                                        }
                                    ],
                                }
                            }
                        ]
                    }
                ]
            }
        ).encode()
        self.sig = "sha256=" + hmac.new(b"test-secret", self.raw, hashlib.sha256).hexdigest()

    def tearDown(self):
        self.db.close()

    def ingest(self, raw=None, signature=None, sender="456", phone="123"):
        raw = self.raw if raw is None else raw
        signature = self.sig if signature is None else signature
        return ingest(self.db, raw, signature, "test-secret", sender, phone)

    def test_dedup(self):
        self.assertEqual(self.ingest(), 1)
        self.assertEqual(self.ingest(), 0)

    def test_wrong_sender(self):
        self.assertEqual(self.ingest(sender="999"), 0)

    def test_wrong_signature(self):
        with self.assertRaises(ValueError):
            self.ingest(signature="invalid")

    def test_wrong_destination(self):
        self.assertEqual(self.ingest(phone="999"), 0)

    def test_malformed_payload_rejected(self):
        raw = b"[]"
        signature = "sha256=" + hmac.new(b"test-secret", raw, hashlib.sha256).hexdigest()
        with self.assertRaises(ValueError):
            self.ingest(raw=raw, signature=signature)

    def test_oversized_payload_rejected_before_signature_validation(self):
        with self.assertRaises(ValueError):
            self.ingest(raw=b"x" * 1_048_577)

    def test_invalid_message_shape_is_ignored(self):
        data = json.loads(self.raw)
        data["entry"][0]["changes"][0]["value"]["messages"] = [None, {"from": "456"}]
        raw = json.dumps(data).encode()
        signature = "sha256=" + hmac.new(b"test-secret", raw, hashlib.sha256).hexdigest()
        self.assertEqual(self.ingest(raw=raw, signature=signature), 0)


if __name__ == "__main__":
    unittest.main()
