from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

SOURCE_SCRIPT = pathlib.Path(__file__).with_name("update-template.py")


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = pathlib.Path(self.temporary.name)
        self.target = self.base / "private"
        self.source = self.base / "public"
        for root in (self.target, self.source):
            (root / "bin").mkdir(parents=True)
            (root / "global/asistente").mkdir(parents=True)
            (root / "brain/_template").mkdir(parents=True)
            (root / "README.md").write_text("Agent-Brain synthetic fixture\n")
            (root / "AGENTS.md").write_text("Synthetic contract\n")
            (root / ".gitignore").write_text("*.local.json\n")
            (root / "brain/README.md").write_text("Synthetic\n")
            (root / "global/README.md").write_text("Synthetic\n")
            (root / "bin/brain-sync.sh").write_text("# synthetic\n")
        shutil.copyfile(SOURCE_SCRIPT, self.target / "bin/update-template.py")
        (self.target / "index.jsonl").write_text(
            '{"id":"demo","name":"Private Demo","path":"brain/demo","status":"active"}\n'
        )
        (self.source / "index.jsonl").write_text("")
        (self.target / "brain/demo").mkdir()
        (self.target / "brain/demo/OBJECTIVES.md").write_text("private objective\n")
        (self.target / "global/PORTFOLIO.md").write_text("private portfolio\n")
        (self.target / "bin/brain-sync.sh").write_text("old code\n")
        (self.target / "global/asistente/runtime.py").write_text("old runtime\n")
        (self.source / "bin/brain-sync.sh").write_text("new code\n")
        (self.source / "global/asistente/runtime.py").write_text("new runtime\n")
        (self.source / "bin/new-feature.py").write_text("# new upstream feature\n")
        (self.source / "bin/__pycache__").mkdir()
        (self.source / "bin/__pycache__/ignored.pyc").write_bytes(b"synthetic bytecode")
        (self.source / "brain/demo").mkdir()
        (self.source / "brain/demo/OBJECTIVES.md").write_text("must not be copied\n")
        (self.source / "global/PORTFOLIO.md").write_text("must not be copied\n")
        self.git("init", "-b", "main")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "fixture")

    def tearDown(self):
        self.temporary.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.target), *args], check=True, capture_output=True, text=True)

    def update(self, *extra):
        return subprocess.run(
            [
                sys.executable,
                str(self.target / "bin/update-template.py"),
                "--source",
                str(self.source),
                "--confirm-private",
                *extra,
            ],
            capture_output=True,
            text=True,
            timeout=20,
        )

    def test_dry_run_and_apply_preserve_operational_memory(self):
        preview = self.update("--dry-run")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertFalse(json.loads(preview.stdout)["applied"])
        self.assertEqual((self.target / "bin/brain-sync.sh").read_text(), "old code\n")
        applied = self.update()
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual((self.target / "bin/brain-sync.sh").read_text(), "new code\n")
        self.assertEqual((self.target / "global/asistente/runtime.py").read_text(), "new runtime\n")
        self.assertTrue((self.target / "bin/new-feature.py").exists())
        self.assertFalse((self.target / "bin/__pycache__/ignored.pyc").exists())
        self.assertEqual((self.target / "brain/demo/OBJECTIVES.md").read_text(), "private objective\n")
        self.assertEqual((self.target / "global/PORTFOLIO.md").read_text(), "private portfolio\n")
        self.assertNotEqual(self.git("status", "--porcelain").stdout, "")

    def test_operational_source_and_dirty_target_rejected(self):
        (self.source / "index.jsonl").write_text('{"id":"private"}\n')
        result = self.update()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.target / "bin/brain-sync.sh").read_text(), "old code\n")
        (self.source / "index.jsonl").write_text("")
        (self.target / "dirty.md").write_text("preserve\n")
        result = self.update()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.target / "dirty.md").read_text(), "preserve\n")

    def test_destination_symlink_rejected_without_external_write(self):
        if os.name == "nt":
            self.skipTest("Symlink fixture requires POSIX")
        outside = self.base / "outside.py"
        outside.write_text("preserve outside\n")
        (self.target / "bin/link.py").symlink_to(outside)
        (self.source / "bin/link.py").write_text("malicious overwrite\n")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "link fixture")
        result = self.update()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(outside.read_text(), "preserve outside\n")


if __name__ == "__main__":
    unittest.main()
