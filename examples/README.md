# Synthetic examples

Only invented, non-identifying information belongs here.

Run the complete offline example:

```bash
python3 examples/run-synthetic.py --target /tmp/agent-brain-demo
```

Use a new target outside the checkout; a sibling `-state` directory is also created. The script builds two projects, selects them from independent agent sessions, writes memory, runs three simulated cycles, applies human-approved evening writing and tests a template update. It performs no external call and does not publish.

Files:

- `demo-project.json`: one registry record example.
- `demo-memory.md` and `demo-ops-memory.md`: fictitious project content.
- `first-session.md`: manual two-agent acceptance prompt.
- `run-synthetic.py`: executable clean-instance acceptance journey.

For real operational data, create a separate private repository as described in `docs/getting-started.md`.
