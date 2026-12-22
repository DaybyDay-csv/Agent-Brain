"""Read-only SessionStart context for Claude Code. Never writes or fails hard."""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def main() -> int:
    try:
        entries = [
            json.loads(line)
            for line in (ROOT / "index.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    except (OSError, ValueError):
        entries = []
    if entries:
        projects = ", ".join(str(item.get("id", "?")) for item in entries[:10])
        print(
            "Agent-Brain private instance detected. "
            f"Registered projects: {projects}. "
            "Select with `python3 bin/brain.py select` before writing project memory; "
            "see docs/claude-code.md and AGENTS.md."
        )
    else:
        print(
            "Agent-Brain public template checkout. Do not store real project data here. "
            "Run `python3 examples/run-synthetic.py --target /tmp/agent-brain-demo` to evaluate, "
            "or create a private instance with bin/setup-private.sh. See docs/claude-code.md."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
