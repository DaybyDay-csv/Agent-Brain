# Agent-Brain

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)


A Git-backed shared memory and operating protocol for humans and AI agents.

## Quick start

Read [Getting started](docs/getting-started.md). To create a new private instance, run `bash bin/setup-private.sh` from the public template checkout. Verify private visibility before entering real data. In the private checkout run `python3 bin/doctor.py` and register a project with `python3 bin/new-project.py demo 'Demo project' --confirm-private`. See [onboarding tools](docs/onboarding-tools.md) and [synthetic examples](examples/demo-memory.md).

## Principles

- The canonical Git branch is the source of truth for recorded project state.
- Agents are interchangeable; project memory persists independently of chat sessions.
- Separate project context from portfolio-wide priorities.
- Record evidence, decisions, commitments and blockers explicitly. Humans approve commitments and consequential actions.
- Work locally when appropriate; synchronize before reading and reconcile changes before publishing.

## Architecture

- `brain/`: project-specific objectives, roadmap, commitments, decisions, blockers, metrics, operations, backlog and session logs.
- `global/`: portfolio, capacity, priorities, dependencies, feedback and daily/weekly reviews.
- `bin/`: synchronization and agent setup utilities.
- `docs/`: setup and operating protocols.
- `examples/`: synthetic examples.
- `index.jsonl`: project registry.

## Daily operating cycle

Morning: review the previous day and propose three priorities. Midday: assess progress and adjust recommendations. Evening: consolidate evidence, open questions and feedback for the next day. Schedules and time zones are configurable.

## Status

Prototype under development. Synthetic assistant tests have passed; onboarding and live integrations require validation. See [delivery status](docs/phase-status.md). Do not store confidential project data in a public repository. Use a separate private operational instance and keep credentials in a secret store.

## License and security

The code and documentation in this public distribution are available under the [MIT License](LICENSE). Keep real project records and credentials in a private operational instance. See [SECURITY.md](SECURITY.md) for handling and reporting guidance.

For a concise technical overview, see [project submission notes](docs/ALIGNERR-SUBMISSION.md).
