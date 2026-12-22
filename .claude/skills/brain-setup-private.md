---
name: brain-setup-private
description: Bootstrap a private Agent-Brain operational instance
---

# Brain Setup Private

Interactive bootstrap of a private Agent-Brain operational repository from the public template.

## Usage
```
/brain-setup-private
```

## Prerequisites
- Authenticated `gh` and `git`
- Public template checkout (this repo)
- New repository name: OWNER/NAME (not DaybyDay-csv/Agent-Brain)

## Behavior
1. Prompt for new private repository (OWNER/NAME)
2. Validate format and not conflicting with template
3. Confirm creation with "yes"
4. Clone public template to temp directory
5. Create private repo via `gh repo create --private --clone`
6. Verify private visibility via API
7. Archive template HEAD and extract to new repo
8. Output next steps: review files, commit, push, run doctor.py

## Security
- Only archives published public template, never caller's operational checkout
- Verifies private visibility before proceeding
- Requires explicit "yes" confirmation
