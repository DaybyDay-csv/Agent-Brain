# Reproducible demo

A complete Agent-Brain workflow any developer can run with no private infrastructure,
credentials, accounts, network or paid services. All data is synthetic.

## Run it

Requirements: Python 3.11+, Git, Bash.

```bash
git clone https://github.com/DaybyDay-csv/Agent-Brain.git
cd Agent-Brain
python3 examples/run-synthetic.py --target /tmp/agent-brain-demo
```

The target must not exist; the script also creates `/tmp/agent-brain-demo-state`.
Inspect the generated instance afterwards, then delete both directories.

## Scenario mapped to steps

| # | Scenario step | What the script does | Where to verify |
|---|---|---|---|
| 1 | An agent starts a project | Copies the template into a new instance and registers two fictitious projects (`demo-studio`, `demo-ops`) with `bin/new-project.py --activate` | `brain/demo-studio/`, `brain/demo-ops/`, `index.jsonl` |
| 2 | Records a decision | Writes synthetic project memory including `DEC-001` in `decisions.md` | `brain/demo-ops/decisions.md` |
| 3 | Executes a task | Agent A selects `demo-studio` by alias and logs `start`/`close` with evidence via `bin/brain.py` | `brain/demo-studio/log/*-agent-a.md` |
| 4 | Saves the result | Commits project memory, session logs and the approved evening review | `git log` in the target, `global/DAILY/2026-01-01.md` |
| 5 | Another agent recovers the context | Agent B selects `demo-ops` by workspace key and runs `bin/brain.py read`; the script asserts the project and `DEC-001` are recovered | `agent_b_recovered` in the JSON output, `-state/agent-b.json` |
| 6 | Continues the work | Agent B appends a synthetic follow-up to `OPERATIONS.md` from the recovered context and commits it | commit `Agent B continues from recovered context` |
| 7 | The system reconciles changes | Runs morning/midday/evening cycles with the simulated provider, human-approved evening `writer.py`, and `update-template.py` which preserves operational memory while updating one outdated template file | `reports`, `writer`, `update` in the JSON output |
| 8 | Git preserves traceability | Every stage is an explicit commit; the script prints the `git_trace` | `git_trace` in the JSON output |

The script fails loudly if coverage is not `COMPLETE` or if the second agent cannot recover the
decision. `external_calls` is `0` and `published` is `false`.

## Expected output (abridged)

```json
{
  "projects": ["demo-studio", "demo-ops"],
  "agent_selections": {"agent-a": "demo-studio", "agent-b": "demo-ops"},
  "agent_b_recovered": {"project": "demo-ops", "decision": "DEC-001"},
  "git_trace": ["... Agent B continues from recovered context", "... Record two synthetic agent sessions", "..."],
  "reviews": {
    "morning": "simulated_human_review_required",
    "midday": "simulated_human_review_required",
    "evening": "simulated_human_review_required"
  },
  "writer": "global/DAILY/2026-01-01.md",
  "update": {"changed_files": ["bin/README.md"], "applied": true, "committed": false},
  "external_calls": 0,
  "published": false
}
```

Exact commit hashes depend on timestamps. The template update leaves the change committed only
if you review and commit it explicitly; the script leaves it uncommitted by design.

## Automated verification

The same journey runs in CI inside the clean-install workflow (`Clean installation`, last step
`python examples/run-synthetic.py`). The unit and integration suites also run offline:

```bash
python3 -m unittest discover -s global/asistente -p 'test_*.py' -v
python3 bin/test_onboarding.py -v
python3 bin/test_sync.py -v
python3 bin/test_update.py -v
python3 bin/test_distribution.py -v
```

## Intentionally not demonstrated

- Live model providers, n8n, WhatsApp/Meta delivery and GitHub repository creation need owner
  credentials and separate acceptance; see `docs/production-checklist.md`.
- Real project data must never be placed in the public template; see `docs/getting-started.md`.
- The simulated provider proves wiring and evidence-reference checks only, not semantic quality.
