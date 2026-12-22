from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class DistributionTests(unittest.TestCase):
    def test_public_structure_contains_no_operational_projects(self):
        self.assertEqual((ROOT / "index.jsonl").read_bytes(), b"")
        raw = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
        tracked = [path.decode("utf-8") for path in raw.split(b"\0") if path]
        for name in tracked:
            path = pathlib.PurePosixPath(name)
            if name.startswith("brain/"):
                self.assertTrue(name.startswith("brain/_template/") or name == "brain/README.md")
            self.assertNotIn("__pycache__", path.parts)
            self.assertNotIn(path.suffix.lower(), (".pyc", ".sqlite", ".sqlite3", ".db", ".pem", ".p12", ".key"))

    def test_n8n_workflows_are_inactive_and_structurally_connected(self):
        for name in ("Brain-Cycles.json", "Brain-Cycles-Bridge.json"):
            workflow = json.loads((ROOT / "global/n8n" / name).read_text())
            self.assertFalse(workflow["active"])
            nodes = {node["name"]: node for node in workflow["nodes"]}
            self.assertEqual(len(nodes), len(workflow["nodes"]))
            schedules = [node for node in nodes.values() if node["type"] == "n8n-nodes-base.scheduleTrigger"]
            self.assertEqual(len(schedules), 3)
            for source, outputs in workflow["connections"].items():
                self.assertIn(source, nodes)
                for group in outputs["main"]:
                    for connection in group:
                        self.assertIn(connection["node"], nodes)
            if "Bridge" in name:
                request = nodes["Run private Brain"]
                self.assertEqual(request["parameters"]["method"], "POST")
                self.assertIn("127.0.0.1:8765", request["parameters"]["url"])
                self.assertEqual(request["parameters"]["genericAuthType"], "httpHeaderAuth")
            else:
                self.assertIn("NOT_CONNECTED", nodes["Safe preview"]["parameters"]["jsCode"])

    def test_default_configs_have_no_spending_or_external_side_effects(self):
        example = json.loads((ROOT / "global/asistente/config.example.json").read_text())
        simulated = json.loads((ROOT / "global/asistente/config.simulated.json").read_text())
        self.assertIsNone(example["model"]["provider"])
        self.assertEqual(simulated["model"]["provider"], "simulated")
        for config in (example, simulated):
            self.assertFalse(config["permissions"]["paid_calls"])
            self.assertFalse(config["permissions"]["write_brain"])
            self.assertFalse(config["permissions"]["send_messages"])
            self.assertFalse(config["transport"]["enabled"])
            self.assertFalse(config["external_snapshots"]["enabled"])

    def test_claude_code_adapter_is_well_formed(self):
        settings = json.loads((ROOT / ".claude/settings.json").read_text())
        for event in ("SessionStart", "PreToolUse"):
            groups = settings["hooks"][event]
            self.assertTrue(groups, event)
            for group in groups:
                for hook in group["hooks"]:
                    marker = "$CLAUDE_PROJECT_DIR/.claude/"
                    self.assertIn(marker, hook["command"])
                    relative = hook["command"].split(marker, 1)[1].rstrip('"')
                    self.assertTrue((ROOT / ".claude" / relative).is_file(), relative)
        commands = sorted((ROOT / ".claude/commands").glob("brain-*.md"))
        self.assertGreaterEqual(len(commands), 10)
        for path in commands:
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), path.name)
            self.assertIn("\ndescription:", text, path.name)
        skill = ROOT / ".claude/skills/agent-brain/SKILL.md"
        self.assertIn("\nname: agent-brain\n", skill.read_text(encoding="utf-8"))
        for relative in (
            ".githooks/pre-commit",
            ".githooks/post-merge",
            "bin/install-git-hooks.sh",
            "CLAUDE.md",
            "docs/claude-code.md",
        ):
            self.assertTrue((ROOT / relative).is_file(), relative)

    def test_claude_bash_guard_blocks_force_push(self):
        guard = ROOT / ".claude/hooks/guard-bash.py"
        def check(command):
            return subprocess.run(
                [sys.executable, str(guard)],
                input=json.dumps({"tool_input": {"command": command}}),
                capture_output=True,
                text=True,
            ).returncode
        self.assertEqual(check("git push origin main"), 0)
        for command in (
            "git push --force origin main",
            "git push -f origin main",
            "git push --force-with-lease origin main",
            "git push --mirror origin",
            "git filter-branch --tree-filter true HEAD",
        ):
            self.assertEqual(check(command), 2, command)

    def test_contracts_and_delivery_tasks_are_current(self):
        contracts = json.loads((ROOT / "global/asistente/contracts.json").read_text())
        self.assertEqual(contracts["version"], 2)
        self.assertIn("question_id", contracts["contracts"]["question"]["required"])
        tasks = json.loads((ROOT / "global/asistente/tareas.json").read_text())["tasks"]
        self.assertEqual(len({task["id"] for task in tasks}), 10)
        for task in tasks:
            if task["status"].startswith("implemented"):
                self.assertTrue(task["evidence"], task["id"])


if __name__ == "__main__":
    unittest.main()
