# Test results

Audit started: 2026-12-17. Final local verification: 2026-12-18. All test data is fictitious. No paid API, real message or production infrastructure is used.

## Baseline

The original checkout passed 11 assistant tests and one onboarding test locally. Those tests did not cover a simulated provider draft, full writer flow, concurrent budget/run reservation, safe retry, template update, real bridge HTTP or publication guards. GitHub clean-install run `49938521092` and security run `49938521213` were green at baseline commit `145eb67`.

## Current offline suite

The expanded suite contains **61 tests** (59 at the 2026-12-18 audit plus 2 Claude Code adapter/guard tests added on 2026-12-22):

| Suite | Tests | What is actually exercised |
|---|---:|---|
| `global/asistente/test_*.py` | 43 | Strict evidence, snapshots, HMAC/feedback, provider policy, spend reconciliation, recovery/retry, three cycles, concurrent runs/budgets, owner-only state, mocked WhatsApp, approved writer and real loopback bridge HTTP |
| `bin/test_onboarding.py` | 4 | Registration, diagnostics, two-agent selection/read/write, ambiguity/conflict/path guards |
| `bin/test_sync.py` | 5 | Local bare-remote pull/publish, private/public visibility, scan failure, divergence and dirty preservation |
| `bin/test_update.py` | 3 | Dry-run/apply, memory preservation, operational-source/dirty rejection, symlink and artifact guards |
| `bin/test_distribution.py` | 6 | Public structure, inactive connected n8n workflows, safe configs, current contracts, Claude Code adapter structure and Bash force-push guard |

Commands:

```bash
python3 -m unittest discover -s global/asistente -p 'test_*.py' -v
python3 bin/test_onboarding.py -v
python3 bin/test_sync.py -v
python3 bin/test_update.py -v
python3 bin/test_distribution.py -v
for file in bin/*.sh; do bash -n "$file"; done
```

Local audit environment: macOS, Python 3.14.6, Git 2.50.1 and Bash 3.2.57. CI additionally targets Python 3.11 and 3.13.

Raw evidence: `evidence/local-tests-2026-12-18.txt` (59 passing tests, shell syntax and diff checks), `evidence/synthetic-e2e-2026-12-18.json` (complete synthetic journey, zero external calls) and `evidence/local-tests-2026-12-22.txt` (61 passing tests after the merge and Claude Code integration).

## End-to-end synthetic owner journey

```bash
python3 examples/run-synthetic.py --target /tmp/agent-brain-demo
```

Verified outcomes:

- Clean new instance with two fictitious projects.
- Independent agent A selected by alias; agent B selected by workspace key.
- Both wrote and read committed session evidence without overwriting each other.
- Morning, midday and evening completed with `simulated_human_review_required` and `COMPLETE` configured-source coverage.
- The human-approved evening Markdown reached `global/DAILY/2026-01-01.md`.
- Template update changed only the intentionally outdated public file and preserved projects, portfolio and state.
- External calls: zero. Publication: not performed.

## Classification

| Capability | Status |
|---|---|
| Unit and integration tests listed above | Real local execution with synthetic data |
| Same-review and budget concurrency | Real subprocess/SQLite execution |
| Loopback n8n bridge | Real HTTP server/request; simulated runtime provider; n8n itself not installed |
| Paid model behavior | Mocked adapter responses and real accounting code; no live provider call |
| WhatsApp acceptance/uncertainty | Mocked provider; no Meta call or real delivery |
| Webhook verification | Real local HMAC/JSON/SQLite code; no public Meta webhook |
| Git publication | Real local Git remotes; simulated `gh` visibility and Gitleaks executable |
| Full GitHub private bootstrap | Pending owner authorization/live evidence |
| Live n8n, provider and WhatsApp activation | Pending credentials and deployment acceptance |
| Seven-day shadow comparison | Pending seven consecutive days |

## Final verification register

- Audited implementation commit: `dcdf2e7` (`Deliver audited offline production candidate`).
- Clean `git archive` installation from that commit: **passed** on 2026-12-18. A fresh Git repository without source history passed all 59 tests, three basic cycles and the complete synthetic journey. Raw output: `evidence/clean-install-2026-12-18.txt`.
- Post-merge state (2026-12-22): `main` at merge `778dd53` and Claude Code rework `de85bba`; all four GitHub Actions workflows green (see `phase-status.md`). The suite now has 61 tests and runs on Python 3.11 and 3.13 in CI.
- Current branch and GitHub Actions links: `phase-status.md`.

A successful simulated or mocked test is never represented as live integration evidence. Any failed or skipped gate remains in `limitations.md` and `production-checklist.md`.
