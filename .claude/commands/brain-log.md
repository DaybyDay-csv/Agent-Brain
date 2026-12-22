---
description: Record a start, change or close event in the Agent-Brain session log
argument-hint: --state /path/agent.json --phase start|change|close --result TEXT --evidence PATH_OR_SHA
allowed-tools: Bash(python3:*)
---

Record a session event with the real CLI:

```bash
python3 bin/brain.py log $ARGUMENTS
```

Rules:
- Use `--phase start` before work, `--phase change` for meaningful updates and `--phase close` when done.
- Include verifiable `--evidence` (path, commit SHA, command).
- Add `--pending`, `--owner` and `--deadline` when known; pass `--timezone` if not configured.
- Logs stay local until reviewed, committed and published. Never put secrets in them.
