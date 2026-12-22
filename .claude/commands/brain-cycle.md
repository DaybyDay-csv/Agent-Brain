---
description: Run an Agent-Brain daily review cycle (morning, midday or evening)
argument-hint: <morning|midday|evening> --config /private/config.json --state /private/runtime
allowed-tools: Bash(python3:*), Read
---

Run one daily review cycle from a synced private checkout:

```bash
python3 global/asistente/runtime.py $ARGUMENTS
```

Constraints:
- `--config` and `--state` must be outside the checkout; the state directory must be owner-only.
- Default configs make no paid calls, no Git writes and no messages.
- A duplicate successful run for the same date/phase fails closed. For interrupted runs read `docs/recovery.md`; never delete the SQLite database to force a retry.
- `coverage: COMPLETE` only means configured inputs loaded; meaning still requires human review.
