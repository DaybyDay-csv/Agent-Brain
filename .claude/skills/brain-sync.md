---
name: brain-sync
description: Synchronize Agent-Brain with canonical remote
---

# Brain Sync

Synchronize local Agent-Brain checkout with canonical remote repository.

## Usage
```
/brain-sync <pull|status|publish>
```

## Commands
- `pull` - Fetch and fast-forward clean canonical checkouts
- `status` - Fetch and report behind/ahead counts
- `publish` - Publish committed, reviewed changes (requires secret scan, verifies remote SHA)

## Behavior
- No force pushes
- No automatic staging or conflict resolution
- Divergent histories or dirty files preserved for manual reconciliation
- Review every outgoing commit for private data
- Use private remote and branch protections
- Git rejects non-fast-forward races; retry after reconciliation

## Environment Variables
- `BRAIN_ROOT` - Repository root (default: current)
- `BRAIN_BRANCH` - Canonical branch (default: main)
- `BRAIN_REMOTE` - Remote name (default: origin)
