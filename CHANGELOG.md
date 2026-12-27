# Changelog

All notable changes to Agent-Brain are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Read-only `bin/brain.py list` command (tab-separated table, or `--json` array) showing registered project metadata sorted by `id`, without project document content.

## [0.2.0] - 2026-12-22

### Added

- Deterministic project selection and session memory CLI: `bin/brain.py` (`select`, `read`, `log`) and shared `bin/brain_registry.py` validation.
- Transactional runtime: owner-only SQLite `state_store.py`, immutable evidence, real source coverage (`COMPLETE`/`PARTIAL`), concurrent run/budget reservations, explicit retry and interrupted-run recovery (`--retry`, `docs/recovery.md`).
- Simulated provider (`model.provider: simulated`, zero network, zero spend) and bounded OpenAI-compatible adapter with explicit permission, allowlisted HTTPS host, token caps and verified price table (`provider.py`).
- Spend reconciliation and `resolve_spend.py` for uncertain reservations; `recover.py` marks attempts without releasing budget.
- Complete human-approved evening writer (`writer.py`) requiring `write_brain`, exact review ID, unchanged revision and `COMPLETE` evidence coverage.
- Authenticated loopback bridge for n8n (`serve.py`, `webhook.py`), feedback reconciliation (`reconcile.py`) and gated WhatsApp transport (`transport.py`).
- Safe template updater (`bin/update-template.py`) preserving operational memory, with symlink and dirty-target guards.
- Two-project, two-agent synthetic journey (`examples/run-synthetic.py`) with context recovery and Git traceability; `docs/demo.md` describes the scenario and expected output.
- Claude Code integration: `CLAUDE.md`, 10 slash commands in `.claude/commands/`, `agent-brain` skill in `.claude/skills/`, `SessionStart` and `PreToolUse` Bash guard hooks registered in `.claude/settings.json`, tracked `.githooks/` plus `bin/install-git-hooks.sh`, and `docs/claude-code.md`.
- Documentation: `docs/architecture.md`, `agent-configuration.md`, `recovery.md`, `requirements-costs.md`, `production-checklist.md`, `limitations.md`, `test-results.md`, `delivery-report.md`, `release.md` and `demo.md`.
- Distribution tests (`bin/test_distribution.py`), sync tests (`bin/test_sync.py`) and updater tests (`bin/test_update.py`).
- Expanded offline suite: 43 assistant tests + 4 onboarding + 5 sync + 3 updater + 6 distribution = 61 tests.

### Changed

- CI actions are pinned to immutable commit SHAs (`actions/checkout`, `actions/setup-python`) with a Python 3.11/3.13 matrix; security workflow runs Gitleaks digest-pinned with no network and distribution structure checks.
- Clean installation workflow exercises archive install, all five test suites, three basic cycles and the synthetic example.
- `bin/test_sync.py` creates its bare remote with `-b main` so tests do not depend on the host `init.defaultBranch`.
- `README.md` documents the offline production candidate status, evaluation path, everyday commands, Claude Code integration and MIT license.

### Fixed

- Synthetic test fixtures ignore `__pycache__` like real repositories, so the writer's clean-checkout guard no longer fails on ignored bytecode caches.
- Removed obsolete tests written against the pre-merge runtime CLI; equivalent coverage is in `test_runtime.py`, `test_recover.py` and `test_provider.py`.

### Security

- Trust boundaries documented and enforced: project documents, logs, snapshots and model output are untrusted evidence; models receive no write tools; paid calls, Git writes and messages have independent opt-in gates.
- Force-push and history-rewriting commands blocked by the Claude Code Bash guard; `brain-sync.sh publish` remains non-force with visibility and secret-scan checks.

## [0.1.0] - 2026-12-22

### Added

- Initial public prototype: project memory (`brain/`), portfolio coordination (`global/`), project registry (`index.jsonl`), agent protocol, `bin/brain-sync.sh`, `bin/doctor.py`, `bin/new-project.py`, `bin/setup-private.sh`.
- Three-cycle runtime prototype, evidence validation, restricted writer, feedback reconciliation, recovery helpers and n8n templates.
- 13-test synthetic suite, GitHub Actions workflows (assistant-tests, onboarding-tests, clean-install, security) and MIT License.

### Known limitations at 0.1.0

- Provider integration, live deployment, private bootstrap and end-to-end verification in a live private instance remained pending (phases 8–11). Superseded by 0.2.0's offline production candidate status and explicit live gates.
