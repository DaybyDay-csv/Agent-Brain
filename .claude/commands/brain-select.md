---
description: Select an Agent-Brain project and lock it for this session
argument-hint: <project-id-or-alias> [--workspace-key KEY] --state /path/outside/repo/agent.json
allowed-tools: Bash(python3:*), Read, Grep, Glob
---

Select the Agent-Brain project for this session using the deterministic CLI.

1. Work only inside a private operational checkout (never the public template).
2. Run the selector with an owner-only state file outside the checkout:

   ```bash
   install -d -m 700 "$(dirname STATE_PATH)"
   python3 bin/brain.py select $ARGUMENTS --session SESSION_ID --state STATE_PATH
   ```

3. If `$ARGUMENTS` is empty, inspect `index.jsonl` read-only and ask the operator which registered project to use. Never guess between candidates.
4. Announce the selected canonical project ID in the first visible response.
5. Read its memory with `/brain-read`, then load `brain/<project>/_index.md` and related documents.
