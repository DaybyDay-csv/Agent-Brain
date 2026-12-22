from __future__ import annotations

import os
import pathlib
import shlex
import shutil
import subprocess
import tempfile
import unittest

SOURCE = pathlib.Path(__file__).resolve().parent
REAL_GIT = shutil.which("git")


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = pathlib.Path(self.temporary.name)
        self.root = self.base / "repo"
        self.bare = self.base / "remote.git"
        self.tools = self.base / "tools"
        self.root.mkdir()
        self.tools.mkdir()
        (self.root / "bin").mkdir()
        shutil.copyfile(SOURCE / "brain-sync.sh", self.root / "bin/brain-sync.sh")
        self.git(self.root, "init", "-b", "main")
        (self.root / "memory.md").write_text("synthetic base\n")
        self.commit(self.root, "base")
        self.git(self.base, "init", "--bare", "-b", "main", str(self.bare))
        self.git(self.root, "remote", "add", "origin", str(self.bare))
        self.git(self.root, "push", "-u", "origin", "main")
        (self.tools / "gh").write_text("#!/bin/bash\nprintf '%s\\n' \"${FAKE_VISIBILITY:-PRIVATE}\"\n")
        (self.tools / "gitleaks").write_text(
            "#!/bin/bash\nprintf '%s\\n' \"$*\" >> \"$FAKE_LOG\"\nexit \"${FAKE_GITLEAKS_EXIT:-0}\"\n"
        )
        (self.tools / "git").write_text(
            "#!/bin/bash\n"
            "if [[ \"$1\" == remote && \"$2\" == get-url ]]; then\n"
            "  printf '%s\\n' 'https://github.com/synthetic/private.git'\n"
            "  exit 0\n"
            "fi\n"
            f"exec {shlex.quote(REAL_GIT)} \"$@\"\n"
        )
        for tool in self.tools.iterdir():
            tool.chmod(0o755)
        self.environment = dict(os.environ)
        self.environment.update(
            {
                "PATH": str(self.tools) + os.pathsep + self.environment["PATH"],
                "BRAIN_ROOT": str(self.root),
                "FAKE_LOG": str(self.base / "scans.log"),
                "HOME": str(self.base / "home"),
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": "/dev/null",
            }
        )

    def tearDown(self):
        self.temporary.cleanup()

    def git(self, root, *args, check=True):
        return subprocess.run(
            [REAL_GIT, "-C", str(root), *args], check=check, capture_output=True, text=True
        )

    def commit(self, root, message):
        self.git(root, "add", ".")
        self.git(root, "-c", "user.name=Synthetic", "-c", "user.email=test@example.invalid", "commit", "-m", message)

    def sync(self, mode="pull", **environment):
        return subprocess.run(
            ["bash", str(self.root / "bin/brain-sync.sh"), mode],
            cwd=self.root,
            env={**self.environment, **environment},
            capture_output=True,
            text=True,
            timeout=30,
        )

    def head(self, root):
        return self.git(root, "rev-parse", "HEAD").stdout.strip()

    def test_pull_fast_forwards_clean_checkout(self):
        other = self.base / "other"
        self.git(self.base, "clone", str(self.bare), str(other))
        (other / "remote.md").write_text("synthetic remote\n")
        self.commit(other, "remote change")
        self.git(other, "push", "origin", "main")
        result = self.sync("pull")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / "remote.md").read_text(), "synthetic remote\n")
        self.assertEqual(self.head(self.root), self.head(self.bare))

    def test_publish_scans_and_verifies_remote_revision(self):
        (self.root / "memory.md").write_text("synthetic local change\n")
        self.commit(self.root, "local change")
        result = self.sync("publish")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.head(self.root), self.head(self.bare))
        scans = (self.base / "scans.log").read_text()
        self.assertIn("git --redact", scans)
        self.assertIn("dir --redact", scans)

    def test_public_destination_fails_before_push(self):
        remote = self.head(self.bare)
        (self.root / "memory.md").write_text("must stay local\n")
        self.commit(self.root, "local only")
        result = self.sync("publish", FAKE_VISIBILITY="PUBLIC")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.head(self.bare), remote)
        self.assertFalse((self.base / "scans.log").exists())

    def test_scan_failure_prevents_publication(self):
        remote = self.head(self.bare)
        (self.root / "memory.md").write_text("synthetic unscanned change\n")
        self.commit(self.root, "unscanned")
        result = self.sync("publish", FAKE_GITLEAKS_EXIT="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.head(self.bare), remote)

    def test_divergence_and_dirty_files_are_preserved(self):
        other = self.base / "other"
        self.git(self.base, "clone", str(self.bare), str(other))
        (other / "remote.md").write_text("remote contribution\n")
        self.commit(other, "remote contribution")
        self.git(other, "push", "origin", "main")
        (self.root / "memory.md").write_text("local contribution\n")
        self.commit(self.root, "local contribution")
        remote = self.head(self.bare)
        local = self.head(self.root)
        result = self.sync("publish")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.head(self.bare), remote)
        self.assertEqual(self.head(self.root), local)
        (self.root / "dirty.md").write_text("preserve me\n")
        pulled = self.sync("pull")
        self.assertNotEqual(pulled.returncode, 0)
        self.assertEqual((self.root / "dirty.md").read_text(), "preserve me\n")


if __name__ == "__main__":
    unittest.main()
