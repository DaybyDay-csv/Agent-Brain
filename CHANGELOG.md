# Changelog

All notable changes to Agent-Brain will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-22

### Added
- Core Brain architecture: project-specific memory (`brain/`), portfolio-wide coordination (`global/`)
- Project registry (`index.jsonl`) with unique IDs and paths
- Agent protocol for project selection, session lifecycle, and global reviews
- Synchronization utilities (`bin/brain-sync.sh`) with pull/publish/status commands
- Onboarding tools: `bin/doctor.py` (prerequisites check), `bin/new-project.py` (project registration)
- Daily operating cycle: morning, midday, evening runtime (`global/asistente/runtime.py`)
- Evidence collection and validation (`global/asistente/evidence.py`, `source_reader.py`)
- Budget guard and model adapter with token caps and verified price tables
- Restricted writer for human-approved changes only (`global/asistente/writer.py`)
- Reconciliation of feedback and approved writing (`global/asistente/reconcile.py`)
- Recovery mechanisms for interrupted cycles (`global/asistente/recover.py`, `recovery.py`)
- Transport layer for message delivery (`global/asistente/transport.py`)
- n8n workflow templates for orchestration (`global/n8n/`)
- Comprehensive test suite (13 tests) covering evidence, feedback, runtime, reconciliation, recovery, writer
- GitHub Actions CI: assistant-tests, onboarding-tests, clean-install, security (gitleaks)
- Security audit: gitleaks scanning, distribution structure checks
- MIT License
- Documentation: getting-started, onboarding-tools, synchronization, agent-protocol, security-audit, phase-status

### Changed
- Fixed GitHub Actions workflows: updated `actions/checkout` to v4 and `actions/setup-python` to v5
- Updated phase-status.md to reflect all CI workflows passing

### Security
- Gitleaks v8.24.2 integrated in CI for full Git history scanning
- Distribution structure validation prevents credential leakage
- Private repository visibility verification required before operational use

## [Unreleased]

### Planned
- Provider integration and live deployment validation (Phase 8)
- Live private repository bootstrap and E2E verification (Phase 9/11)
- Operational security audit completion (Phase 10)
- PyPI package distribution
- Native Claude Code integration
- Reproducible demo with synthetic data
- Benchmark suite vs. non-Agent-Brain workflow
