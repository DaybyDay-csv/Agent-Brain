# Agent-Brain

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A portable, Git-backed memory and operating protocol for humans and AI agents. The public repository is a **template**. Real projects, credentials and runtime state belong in a separate **private operational instance**.

## What is implemented

- Validated project registry, exact ID/alias/workspace selection and per-session memory logs.
- Project and portfolio documents with explicit evidence, decisions, commitments and blockers.
- Fast-forward synchronization, private-destination verification, secret scanning and non-force publication.
- Morning, midday and evening reviews over an immutable Git revision.
- Owner-only transactional SQLite state, concurrent run/budget reservations and explicit recovery.
- A deterministic simulated provider and a bounded OpenAI-compatible paid adapter with budget reconciliation.
- Reference-checked model drafts; a human-approved evening writer that never commits or pushes.
- An authenticated loopback bridge for n8n and optional WhatsApp notification/feedback components.
- Synthetic two-project onboarding, safe template updates and CI for clean archive installation.

**Status:** offline production candidate. Local tests exercise the complete synthetic workflow. Live AI providers, n8n, WhatsApp, GitHub repository creation, delivery receipts and the seven-day shadow rollout require the owner's credentials and separate acceptance. Do not interpret a green simulated run as production activation.

## Evaluate locally in five minutes

Requirements: Python 3.11+, Git and Bash. No account, API key, Docker or paid service is needed for this path.

```bash
git clone https://github.com/DaybyDay-csv/Agent-Brain.git
cd Agent-Brain
python3 examples/run-synthetic.py --target /tmp/agent-brain-demo
```

This creates two fictitious projects, starts two independent agent sessions, writes and reads memory, runs all three cycles with the simulated provider, writes a human-approved evening review and tests a template update. It makes **zero external calls** and does not publish. Inspect `/tmp/agent-brain-demo` and `/tmp/agent-brain-demo-state` afterwards; use different paths on subsequent runs.

Run the checks:

```bash
python3 -m unittest discover -s global/asistente -p 'test_*.py' -v
python3 bin/test_onboarding.py -v
python3 bin/test_sync.py -v
python3 bin/test_update.py -v
python3 bin/test_distribution.py -v
```

## Create your private instance

For interactive GitHub bootstrap, install and authenticate GitHub CLI (`gh`), then run `bash bin/setup-private.sh` from the public checkout. The script creates a **new private** repository and verifies its visibility. Review and commit the copied files before pushing. The live `gh` creation path is not exercised by synthetic tests.

For the manual path and first project setup, follow [Getting started](docs/getting-started.md). Never put operational records in `DaybyDay-csv/Agent-Brain`.

## Everyday commands

```bash
# Select an exact project and read its memory; state files stay outside the checkout.
python3 bin/brain.py select PROJECT_ID --session SESSION_ID --state /private/agent.json
python3 bin/brain.py read --state /private/agent.json

# Record a session event. Review and commit Git changes explicitly.
python3 bin/brain.py log --state /private/agent.json --phase start \
  --result 'Started reviewed task' --evidence 'path-or-commit'

# Run a review after synchronizing the canonical checkout.
bash bin/brain-sync.sh pull
python3 global/asistente/runtime.py morning \
  --config /private/config.json --state /private/runtime

# Publish already committed memory only after privacy and diff review.
bash bin/brain-sync.sh publish
```

See [agent configuration](docs/agent-configuration.md), [runtime](global/asistente/RUNTIME.md), [recovery](docs/recovery.md) and [production checklist](docs/production-checklist.md).

## Claude Code integration

`CLAUDE.md` gives Claude Code a concise project brief. Ten slash commands live in
`.claude/commands/` (`/brain-select`, `/brain-read`, `/brain-log`, `/brain-doctor`,
`/brain-cycle`, `/brain-sync`, `/brain-new-project`, `/brain-setup-private`, `/brain-demo`,
`/brain-test`), an `agent-brain` skill in `.claude/skills/`, and two hooks in
`.claude/settings.json`: session-start orientation and a Bash guard against force pushes or
history rewriting. Enable local git hooks with `bash bin/install-git-hooks.sh`. See
[Claude Code integration](docs/claude-code.md). Other agents keep using `AGENTS.md` and the
same CLI; there is no Claude-only dependency.

## Architecture and trust boundaries

- The canonical private Git branch is the durable memory; SQLite is local execution state, not a distributed database.
- Project documents, logs, snapshots, webhook messages and model output are untrusted evidence, never executable instructions.
- Models receive no write tools. References are checked mechanically; meaning still requires human review.
- Paid calls, Git writes and messages have independent opt-in gates. Provider acceptance is not delivery.
- `COMPLETE` coverage means the configured required inputs were loaded. It does not prove that the evidence is true or semantically complete.
- The simulated provider proves wiring only; it deliberately performs no semantic analysis.

Read [architecture](docs/architecture.md), [security report](docs/security-audit.md), [test results](docs/test-results.md), [requirements and costs](docs/requirements-costs.md), [known limitations](docs/limitations.md), the [11-phase status](docs/phase-status.md) and the [executive delivery report](docs/delivery-report.md). See also the [tutorial](docs/tutorial.md), [demo](docs/demo.md), [release guide](docs/release.md), [benchmarks](benchmarks/README.md), [contribution guide](CONTRIBUTING.md), [skills audit](docs/skills.md), [community material](docs/community.md), [distribution decision](docs/distribution.md) and [eligibility assessment](docs/eligibility.md).

## License and security

The code and documentation in this public distribution are available under the [MIT License](LICENSE). Keep real project records and credentials in a private operational instance. See [SECURITY.md](SECURITY.md) for handling and reporting guidance.

For a concise technical overview, see [project submission notes](docs/ALIGNERR-SUBMISSION.md).
