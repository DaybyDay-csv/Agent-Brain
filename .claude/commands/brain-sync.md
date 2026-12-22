---
description: Pull, inspect or publish the Agent-Brain canonical branch
argument-hint: <pull|status|publish>
allowed-tools: Bash(bash:*), Bash(python3:*)
---

Use the synchronization wrapper:

```bash
bash bin/brain-sync.sh $ARGUMENTS
```

- `pull`: fast-forward only; divergent or dirty checkouts are preserved.
- `status`: fetch and show behind/ahead counts.
- `publish`: only already committed, reviewed changes; runs secret scanning and verifies the remote SHA. Never force-pushes.
Review every outgoing commit for private data before `publish`.
