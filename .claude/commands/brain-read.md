---
description: Read the selected Agent-Brain project memory from the session state file
argument-hint: --state /path/outside/repo/agent.json
allowed-tools: Bash(python3:*), Read
---

Read project memory for the current session:

```bash
python3 bin/brain.py read --state $ARGUMENTS
```

If the command fails, the session has no valid selection. Run `/brain-select` first instead of guessing a project.
