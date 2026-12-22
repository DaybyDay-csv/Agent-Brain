---
description: Run Agent-Brain local diagnostics and registry validation
argument-hint: [--require-publish]
allowed-tools: Bash(python3:*)
---

Run the read-only diagnostics:

```bash
python3 bin/doctor.py $ARGUMENTS
```

Report `ready`, each failed check and the manual notes (`private_visibility`, `live_integrations`). Use `--require-publish` before publishing to require `gh` and `gitleaks`.
