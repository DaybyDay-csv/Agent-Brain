---
name: brain-new-project
description: Register a new project in Agent-Brain private instance
---

# Brain New Project

Register a new project in a private Agent-Brain operational instance.

## Usage
```
/brain-new-project <project-id> <project-name>
```

## Prerequisites
- Must be in a private operational checkout (not public template)
- Clean git status
- Private repository visibility verified

## Behavior
1. Validate project-id format: lowercase alphanumeric with hyphens, max 64 chars
2. Validate project-name not empty, no control chars
3. Check git status clean
4. Verify project doesn't already exist
5. Check name not ambiguous with existing projects
6. Copy brain/_template to brain/<project-id>
7. Append registry entry to index.jsonl with status "proposed"
8. Output: "Project created as proposed. Fill documents, update global/PORTFOLIO.md, review registry, activate and commit explicitly."

## Post-creation Steps
1. Fill all 9 project documents in brain/<project-id>/
2. Update global/PORTFOLIO.md
3. Change status to "active" in index.jsonl
4. Review diff
5. Commit and push via brain-sync.sh publish
