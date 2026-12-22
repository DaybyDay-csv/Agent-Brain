---
description: Register a new project in a private Agent-Brain instance
argument-hint: <project-id> "Project name" [--alias ALIAS] [--workspace-key KEY] [--activate] --confirm-private
allowed-tools: Bash(python3:*)
---

Register a project only in a clean private operational checkout:

```bash
python3 bin/new-project.py $ARGUMENTS
```

- Verify repository visibility is PRIVATE first; `--confirm-private` is an operator assertion.
- IDs must be lowercase letters, digits and hyphens (max 64 chars).
- Without `--activate` the entry is created as `proposed`; fill the nine documents and review the diff before activating and committing.
- Never run concurrently with other writers.
