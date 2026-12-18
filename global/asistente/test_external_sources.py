import json
import pathlib
import tempfile
import unittest

from external_sources import load


class ExternalSourceTests(unittest.TestCase):
    def test_allowlist_and_deduplication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            data = {
                "source": "calendar",
                "items": [
                    {
                        "id": "event-1",
                        "project_id": "demo",
                        "observed_at": "2026-01-01T10:00:00+00:00",
                        "text": "Synthetic event",
                    }
                ],
            }
            (root / "snapshot.json").write_text(json.dumps(data))
            result = load(root, {"demo"}, {"calendar"})
            self.assertEqual(result["external:calendar:event-1"]["verification"], "imported_unverified")
            with self.assertRaises(ValueError):
                load(root, {"other"}, {"calendar"})
            with self.assertRaises(ValueError):
                load(root, {"demo"}, {"other"})
            (root / "duplicate.json").write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                load(root, {"demo"}, {"calendar"})

    def test_naive_timestamp_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            (root / "snapshot.json").write_text(
                json.dumps(
                    {
                        "source": "calendar",
                        "items": [
                            {"id": "e", "project_id": "demo", "observed_at": "2026-01-01", "text": "x"}
                        ],
                    }
                )
            )
            with self.assertRaises(ValueError):
                load(root, {"demo"}, {"calendar"})


if __name__ == "__main__":
    unittest.main()
