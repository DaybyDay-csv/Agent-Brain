---
name: brain-project-select
description: Select and verify Agent-Brain project for current session
---

# Brain Project Selection

Select the active Agent-Brain project following the protocol in AGENTS.md and bin/zcode-project-selection.md.

## Usage
```
/brain-project-select [project-name]
```

## Behavior
1. If project-name provided, verify it exists in index.jsonl and brain/<project>/
2. If no project-name, check current workspace for registered mapping
3. If ambiguous, list candidates and ask for clarification
4. Announce selection: "Brain: <canonical project>"
5. Load project index, objectives, roadmap, commitments, decisions, blockers, metrics, operations, backlog, recent logs
6. Load global PORTFOLIO.md, CAPACITY.md, PRIORITIES.md when relevant

## Verification
- Project index exists at brain/<project>/_index.md
- Project ID unique in index.jsonl
- Status is "active" (not "proposed")
