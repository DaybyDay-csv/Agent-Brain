---
description: Run the full Agent-Brain offline test suite
argument-hint: [assistant|bin|all]
allowed-tools: Bash(python3:*), Bash(bash:*)
---

Run the offline checks:

```bash
python3 -m unittest discover -s global/asistente -p 'test_*.py' -v
python3 bin/test_onboarding.py -v
python3 bin/test_sync.py -v
python3 bin/test_update.py -v
python3 bin/test_distribution.py -v
```

Default to all suites. Summarize failures with their exact test names; never claim a pass without the output.
