from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

SOURCE = pathlib.Path(__file__).resolve().parent


class OnboardingTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = pathlib.Path(self.temporary.name)
        self.root = self.base / "instance"
        (self.root / "bin").mkdir(parents=True)
        for name in ("new-project.py", "doctor.py", "brain.py", "brain_registry.py"):
            shutil.copyfile(SOURCE / name, self.root / "bin" / name)
        shutil.copytree(SOURCE.parent / "brain/_template", self.root / "brain/_template")
        (self.root / "index.jsonl").write_text("")
        (self.root / ".gitignore").write_text("__pycache__/\n*.pyc\n")
        self.git("init", "-b", "main")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "fixture")

    def tearDown(self):
        self.temporary.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True)

    def invoke(self, script, *args):
        return subprocess.run(
            [sys.executable, str(self.root / "bin" / script), *args],
            capture_output=True,
            text=True,
            timeout=20,
        )

    def create(self, project="demo", name="Demo", alias="Demo Alias", workspace="demo-workspace"):
        return self.invoke(
            "new-project.py",
            project,
            name,
            "--alias",
            alias,
            "--workspace-key",
            workspace,
            "--activate",
            "--confirm-private",
        )

    def select(self, state, session, query=None, workspace=None):
        args = ["select"]
        if query:
            args.append(query)
        if workspace:
            args.extend(["--workspace-key", workspace])
        args.extend(["--session", session, "--state", str(state)])
        return self.invoke("brain.py", *args)

    def test_registration_and_diagnostics(self):
        self.assertNotEqual(self.invoke("new-project.py", "demo", "Demo").returncode, 0)
        self.assertNotEqual(self.invoke("new-project.py", "../escape", "Demo", "--confirm-private").returncode, 0)
        result = self.create()
        self.assertEqual(result.returncode, 0, result.stderr)
        entry = json.loads((self.root / "index.jsonl").read_text())
        self.assertEqual(entry["status"], "active")
        self.assertEqual(entry["workspace_keys"], ["demo-workspace"])
        self.assertTrue((self.root / "brain/demo/_index.md").exists())
        self.assertNotEqual(self.create().returncode, 0)
        self.assertNotEqual(self.create("other", "Other", "Demo Alias", "other-workspace").returncode, 0)
        doctor = self.invoke("doctor.py")
        self.assertEqual(doctor.returncode, 0, doctor.stderr)
        output = json.loads(doctor.stdout)
        self.assertTrue(output["ready"])
        self.assertTrue(output["checks"]["registry"])

    def test_two_agents_select_read_and_append_memory(self):
        self.assertEqual(self.create().returncode, 0)
        first = self.select(self.base / "a.json", "agent-a", query="Demo Alias")
        second = self.select(self.base / "b.json", "agent-b", workspace="demo-workspace")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(json.loads(first.stdout)["currentProject"], "demo")
        self.assertEqual(json.loads(second.stdout)["currentProject"], "demo")
        for state in ("a.json", "b.json"):
            read = self.invoke("brain.py", "read", "--state", str(self.base / state))
            self.assertEqual(read.returncode, 0, read.stderr)
            self.assertIn("OBJECTIVES.md", json.loads(read.stdout)["documents"])
        for state, session, phase in (("a.json", "agent-a", "start"), ("a.json", "agent-a", "close"), ("b.json", "agent-b", "start")):
            logged = self.invoke(
                "brain.py",
                "log",
                "--state",
                str(self.base / state),
                "--phase",
                phase,
                "--result",
                f"Synthetic {phase} by {session}",
                "--evidence",
                "synthetic-fixture",
            )
            self.assertEqual(logged.returncode, 0, logged.stderr)
        first_logs = list((self.root / "brain/demo/log").glob("*-agent-a.md"))
        second_logs = list((self.root / "brain/demo/log").glob("*-agent-b.md"))
        self.assertEqual(len(first_logs), 1)
        self.assertEqual(len(second_logs), 1)
        self.assertIn("Synthetic start by agent-a", first_logs[0].read_text())
        self.assertIn("Synthetic close by agent-a", first_logs[0].read_text())
        self.assertIn("Synthetic start by agent-b", second_logs[0].read_text())

    def test_selection_fails_closed_on_missing_conflicting_or_ambiguous_input(self):
        self.assertEqual(self.create().returncode, 0)
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "Add demo")
        self.assertEqual(self.create("ops", "Operations", "Ops Alias", "ops-workspace").returncode, 0)
        self.assertNotEqual(self.select(self.base / "none.json", "agent-none").returncode, 0)
        conflict = self.select(self.base / "conflict.json", "agent-conflict", "demo", "ops-workspace")
        self.assertNotEqual(conflict.returncode, 0)
        self.assertFalse((self.base / "conflict.json").exists())
        entries = [json.loads(line) for line in (self.root / "index.jsonl").read_text().splitlines()]
        entries[1]["aliases"] = ["Demo Alias"]
        (self.root / "index.jsonl").write_text("".join(json.dumps(entry) + "\n" for entry in entries))
        self.assertNotEqual(self.select(self.base / "ambiguous.json", "agent-x", "Demo Alias").returncode, 0)

    def test_list_projects_text_json_empty_and_invalid(self):
        empty_text = self.invoke("brain.py", "list")
        self.assertEqual((empty_text.returncode, empty_text.stdout), (0, ""))
        empty_json = self.invoke("brain.py", "list", "--json")
        self.assertEqual(json.loads(empty_json.stdout), [])
        entries = [
            {"id": "zeta", "name": "Zeta", "path": "brain/zeta", "status": "paused",
             "aliases": ["Z"], "workspace_keys": ["zeta-ws"], "content": "SENTINEL"},
            {"id": "alpha", "name": "Alpha", "path": "brain/alpha", "status": "active"},
        ]
        (self.root / "index.jsonl").write_text(
            "".join(json.dumps(entry) + "\n" for entry in entries)
        )
        text = self.invoke("brain.py", "list")
        self.assertEqual(text.returncode, 0, text.stderr)
        self.assertLess(text.stdout.index("alpha"), text.stdout.index("zeta"))
        self.assertIn("brain/zeta\tpaused\tZ\tzeta-ws", text.stdout)
        self.assertNotIn("SENTINEL", text.stdout)
        listed = json.loads(self.invoke("brain.py", "list", "--json").stdout)
        self.assertEqual(
            listed,
            [
                {"id": "alpha", "name": "Alpha", "path": "brain/alpha",
                 "status": "active", "aliases": [], "workspace_keys": []},
                {"id": "zeta", "name": "Zeta", "path": "brain/zeta",
                 "status": "paused", "aliases": ["Z"], "workspace_keys": ["zeta-ws"]},
            ],
        )
        unknown = self.invoke("brain.py", "list", "--bogus")
        self.assertEqual((unknown.returncode, unknown.stdout), (2, ""))
        (self.root / "index.jsonl").write_text('{\"id\": \"bad\"}\n')
        invalid = self.invoke("brain.py", "list", "--json")
        self.assertEqual((invalid.returncode, invalid.stdout), (2, ""))

    def test_tampered_session_cannot_escape_log_directory(self):
        self.assertEqual(self.create().returncode, 0)
        state = self.base / "a.json"
        self.assertEqual(self.select(state, "agent-a", query="demo").returncode, 0)
        data = json.loads(state.read_text())
        data["sessionId"] = "../escape"
        state.write_text(json.dumps(data))
        result = self.invoke(
            "brain.py",
            "log",
            "--state",
            str(state),
            "--phase",
            "start",
            "--result",
            "Synthetic",
            "--evidence",
            "fixture",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / "brain/demo/escape").exists())


if __name__ == "__main__":
    unittest.main()
