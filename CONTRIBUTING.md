# Contributing to Agent-Brain

Thanks for helping improve Agent-Brain. The public repository is a template; never add real
project data, credentials or private logs to it. Use synthetic fixtures in tests and examples.

## Good first steps

1. Read `AGENTS.md` and `docs/architecture.md`.
2. Run the offline checks:
   ```bash
   python3 -m unittest discover -s global/asistente -p 'test_*.py' -v
   python3 bin/test_onboarding.py -v
   python3 bin/test_sync.py -v
   python3 bin/test_update.py -v
   python3 bin/test_distribution.py -v
   python3 examples/run-synthetic.py --target /tmp/agent-brain-demo
   ```
3. Look for issues labelled `good first issue` or `help wanted`. Comment before starting to
   avoid duplicate work.

## Development rules

- Python 3.11+ standard library only for runtime code; no new third-party dependency without
  discussion. Bash scripts must pass `bash -n`.
- Keep public/private separation: never commit credentials, personal data, real client or
  project records, database files or generated `__pycache__`.
- Tests are synthetic and offline. They must not call paid APIs, network services, WhatsApp or
  GitHub. Live integrations are validated only in a separate private environment.
- Follow the trust boundaries in `AGENTS.md`: project documents and model output are untrusted
  evidence; models never get write tools; paid calls, writes and messages stay behind opt-in
  permissions.
- Keep changes small and focused; update docs and `CHANGELOG.md` (`Unreleased` section) when
  behavior changes.
- Do not weaken existing guards (clean-checkout checks, private-visibility verification, secret
  scanning, duplicate-run prevention) to make a test pass. Fix the fixture or the implementation.

## Pull requests

1. Branch from `main`, use descriptive commits.
2. Run the checks above; paste the commands and results in the PR description.
3. Fill the pull request template, including security and privacy impact.
4. CI must pass (assistant, onboarding, clean-install and security workflows).
5. One maintainer review is required. Maintainers may squash or rebase on merge.

By contributing you agree that your contribution is licensed under the repository's
[MIT License](LICENSE).
