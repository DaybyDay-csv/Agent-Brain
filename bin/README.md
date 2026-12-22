# Utilities

- `brain.py`: deterministic project selection, bounded memory reads and per-session logs.
- `brain_registry.py`: shared registry validation and exact matching.
- `new-project.py`: atomic local project registration; no commit or push.
- `doctor.py`: local prerequisite and registry checks; no live visibility claim.
- `brain-sync.sh`: pull/status/publish with private-destination and scan guards.
- `setup-private.sh`: interactive new private GitHub bootstrap using authenticated `gh`.
- `install-zcode-command.sh` / `install-mac-sync.sh`: optional host adapters.
- `install-git-hooks.sh`: enable the tracked `.githooks/` checks in this checkout (`core.hooksPath`).
- `update-template.py`: allowlisted update preserving operational memory.

Tests: `test_onboarding.py`, `test_sync.py`, `test_update.py` and `test_distribution.py`. All use synthetic local fixtures and no external service.

See `../docs/release.md` for install/upgrade/uninstall and `../docs/tutorial.md` for a CLI walkthrough. Claude Code commands in `../.claude/commands/` call these tools.

Report issues and feedback using the templates in `../.github/ISSUE_TEMPLATE/` and the guide in `../CONTRIBUTING.md`.
