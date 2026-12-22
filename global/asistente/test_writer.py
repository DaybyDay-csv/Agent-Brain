import pathlib
import tempfile
import unittest

import fixture


class WriterTests(unittest.TestCase):
    def test_complete_evening_flow_and_guards(self):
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
            approved = base / "approved.md"
            approved.write_text("Human-approved synthetic evening review\n")

            def write(approval=review_id):
                return fixture.run(
                    root / "global/asistente/writer.py",
                    "--state",
                    str(state),
                    "--config",
                    str(config),
                    "--review",
                    review_id,
                    "--approve",
                    approval,
                    "--markdown",
                    str(approved),
                )

            self.assertNotEqual(write().returncode, 0)  # write_brain=false
            fixture.update_config(config, permissions={"write_brain": True})
            self.assertNotEqual(write("wrong").returncode, 0)
            target = root / "global/DAILY/2026-01-01.md"
            self.assertFalse(target.exists())
            written = write()
            self.assertEqual(written.returncode, 0, written.stderr)
            self.assertEqual(target.read_text(), "Human-approved synthetic evening review\n")
            self.assertNotEqual(write().returncode, 0)  # dirty checkout / existing destination

    def test_revision_change_invalidates_approval(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = pathlib.Path(temporary)
            root = fixture.make_repository(base)
            config = fixture.configuration(base)
            fixture.update_config(config, permissions={"write_brain": True})
            state = base / "state"
            review_id = "2026-01-01-evening"
            self.assertEqual(
                fixture.run_cycle(
                    root, config, state, "evening", "--now", "2026-01-01T22:00:00+00:00"
                ).returncode,
                0,
            )
            approved = base / "approved.md"
            approved.write_text("Approved before synthetic revision change")
            (root / "brain/demo/BACKLOG.md").write_text("New synthetic commit")
            fixture.commit(root, "Advance synthetic brain")
            result = fixture.run(
                root / "global/asistente/writer.py",
                "--state",
                str(state),
                "--config",
                str(config),
                "--review",
                review_id,
                "--approve",
                review_id,
                "--markdown",
                str(approved),
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((root / "global/DAILY/2026-01-01.md").exists())

    def test_partial_review_is_not_eligible(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = pathlib.Path(temporary)
            root = fixture.make_repository(base)
            (root / "brain/demo/OBJECTIVES.md").unlink()
            fixture.commit(root, "Synthetic missing source")
            config = fixture.configuration(base)
            fixture.update_config(config, permissions={"write_brain": True})
            state = base / "state"
            review_id = "2026-01-01-evening"
            self.assertEqual(
                fixture.run_cycle(
                    root, config, state, "evening", "--now", "2026-01-01T22:00:00+00:00"
                ).returncode,
                0,
            )
            approved = base / "approved.md"
            approved.write_text("Must not be written")
            result = fixture.run(
                root / "global/asistente/writer.py",
                "--state",
                str(state),
                "--config",
                str(config),
                "--review",
                review_id,
                "--approve",
                review_id,
                "--markdown",
                str(approved),
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((root / "global/DAILY/2026-01-01.md").exists())


if __name__ == "__main__":
    unittest.main()
