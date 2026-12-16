# Agent-Brain

A Git-backed shared memory and operating protocol for humans and AI agents.

## Principles

- The canonical Git branch is the source of truth for recorded project state.
- Agents are interchangeable; project memory persists independently of chat sessions.
- Separate project context from portfolio-wide priorities.
- Record evidence, decisions, commitments and blockers explicitly. Humans approve commitments and consequential actions.
- Work locally when appropriate; synchronize before reading and reconcile changes before publishing.

## Architecture

- `brain/`: project-specific objectives, roadmap, commitments, decisions, blockers, metrics, operations, backlog and session logs.
- `global/`: portfolio, capacity, priorities, dependencies, feedback and daily/weekly reviews.
- `bin/`: synchronization and agent setup utilities (planned).
- `docs/`: setup and operating protocols (planned).
- `examples/`: synthetic examples (planned).
- `index.jsonl`: project registry.

## Daily operating cycle

Morning: review the previous day and propose three priorities. Midday: assess progress and adjust recommendations. Evening: consolidate evidence, open questions and feedback for the next day. Schedules and time zones are configurable.

## Status

Foundation under development. Automation and synchronization utilities are not yet installed or validated. Do not store confidential project data in a public repository. Use a separate private operational instance and keep credentials in a secret store.
