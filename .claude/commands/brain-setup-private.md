---
description: Bootstrap a new private Agent-Brain operational repository
argument-hint: <OWNER/REPOSITORY>
allowed-tools: Bash(bash:*), Bash(gh:*), Bash(git:*)
---

Explain the consequences, then run the interactive bootstrap from the public template checkout:

```bash
bash bin/setup-private.sh
```

It requests `OWNER/REPOSITORY`, requires typing `yes`, creates a new private repository with `gh`, and verifies `visibility == PRIVATE`. It never commits or pushes the imported files for you. Do not use the public repository for operational data and do not run both bootstrap paths for the same target.
