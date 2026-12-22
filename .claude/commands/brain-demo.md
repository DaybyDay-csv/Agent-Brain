---
description: Run the reproducible Agent-Brain synthetic demo
argument-hint: [target-directory]
allowed-tools: Bash(python3:*)
---

Run the offline synthetic workflow (two projects, two agent sessions, three cycles, evening writer and template update):

```bash
python3 examples/run-synthetic.py --target ${ARGUMENTS:-/tmp/agent-brain-demo}
```

The target must not already exist. The script makes zero external calls and does not publish. Report the JSON summary and point to the generated instance and `-state` directory.
