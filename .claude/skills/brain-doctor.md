---
name: brain-doctor
description: Run Agent-Brain prerequisites and registry check
---

# Brain Doctor

Run local installation checks for Agent-Brain prerequisites and registry structure.

## Usage
```
/brain-doctor
```

## Checks Performed
- `git` available
- `bash` available
- `gitleaks` available
- Python 3.11+
- Registry (index.jsonl) valid: unique IDs, correct paths, _index.md exists
- Template exists at brain/_template/_index.md
- Git checkout valid

## Output
JSON with checks object and manual verification notes for private visibility and live integrations.

## Exit Code
0 if all checks pass, 1 otherwise.
