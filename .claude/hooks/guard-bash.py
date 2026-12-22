"""PreToolUse Bash guard: block history-rewriting or destructive pushes."""
from __future__ import annotations

import json
import re
import sys

BLOCKED = (
    (re.compile(r"\bgit\b[^\n;|&]*\bpush\b[^\n;|&]*(--force-with-lease|--force\b|--mirror\b|--delete\b|(?<!\S)-f(?!\S))"), "force/mirror/delete push is not allowed by Agent-Brain policy; use a reviewed non-force publish"),
    (re.compile(r"\bgit\b[^\n;|&]*\b(filter-branch|filter-repo)\b"), "history rewriting is not allowed by Agent-Brain policy"),
)


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        command = str(payload.get("tool_input", {}).get("command", ""))
    except (ValueError, AttributeError):
        return 0
    for pattern, message in BLOCKED:
        if pattern.search(command):
            print(f"Blocked: {message}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
