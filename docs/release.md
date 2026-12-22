# Installation, upgrade and uninstall

Agent-Brain is distributed as a Git repository and GitHub release archive. There is no
compiled binary and no runtime dependency outside Python 3.11+ standard library, Git and Bash.

## Versioning

- Semantic Versioning (`MAJOR.MINOR.PATCH`), see [CHANGELOG.md](../CHANGELOG.md).
- `0.x` releases are pre-1.0: the CLI and file layout are stable enough to evaluate, but
  interfaces may change with a minor bump. A release marked **offline production candidate**
  has passed all offline checks; live integrations still require the gates in
  [production-checklist.md](production-checklist.md).
- Tags are annotated `vX.Y.Z`; GitHub Releases carry the same notes as the changelog.
- Every release must have green CI on the tagged commit (assistant, onboarding, clean-install
  and security workflows).

## Install

### Evaluation (public template, no credentials)

```bash
git clone https://github.com/DaybyDay-csv/Agent-Brain.git
cd Agent-Brain
python3 bin/doctor.py
python3 examples/run-synthetic.py --target /tmp/agent-brain-demo
```

Requirements: Git, Bash, Python 3.11+; optional Gitleaks v8 and GitHub CLI for publishing.

### Private operational instance (required for real data)

```bash
git clone https://github.com/DaybyDay-csv/Agent-Brain.git agent-brain-template
cd agent-brain-template
bash bin/setup-private.sh      # interactive: creates a NEW private repo and verifies visibility
```

Or follow the manual archive path in [getting-started.md](getting-started.md). Never store real
project records in the public repository. Verify `gh repo view OWNER/PRIVATE --json visibility`
prints `PRIVATE` before entering data.

## Initial configuration

1. Run diagnostics: `python3 bin/doctor.py` (add `--require-publish` to require `gh` and `gitleaks`).
2. Register a project in the private checkout:

   ```bash
   python3 bin/new-project.py demo 'Demo project' --alias Demo --workspace-key demo-ws \
     --activate --confirm-private
   ```

3. Fill the nine documents under `brain/demo/` and update `global/PORTFOLIO.md`; review the diff.
4. Copy `global/asistente/config.example.json` to a path **outside** the checkout (mode 600) and
   edit timezone, language and schedule. Defaults keep `paid_calls`, `write_brain`,
   `send_messages` and transport disabled. For a no-cost realistic test use
   `global/asistente/config.simulated.json`.
5. Keep runtime state outside the checkout in an owner-only directory (`700`).
6. Optional local git hooks: `bash bin/install-git-hooks.sh`.
7. Optional host adapters: `bash bin/install-zcode-command.sh`, the Claude Code files in
   `.claude/`, or the ZCode/OpenCode installers.

### Diagnostic command

```bash
python3 bin/doctor.py
python3 bin/doctor.py --require-publish
```

It reports `checks`, `publishing_tools`, `ready` and explicit manual notes for private
visibility and live integrations. It performs no network call.

## Functional example

```bash
python3 examples/run-synthetic.py --target /tmp/agent-brain-demo
```

See [demo.md](demo.md) for the step-by-step scenario and expected output. It makes zero
external calls and leaves no published state.

## Upgrade

The safe path preserves operational memory and only updates allowlisted template files:

```bash
# From a updated public template checkout (or after git pull of the template)
python3 bin/update-template.py --source /path/to/public-Agent-Brain --confirm-private --dry-run
python3 bin/update-template.py --source /path/to/public-Agent-Brain --confirm-private
git -C /path/to/private-instance diff
git -C /path/to/private-instance add -p && git -C /path/to/private-instance commit -m "Update Agent-Brain template"
```

`update-template.py` refuses operational sources, dirty targets and symlink escapes; it preserves
`index.jsonl`, projects and private state. Everything under `global/asistente/`, `bin/` and
docs is updated from the allowlist; read the diff and commit explicitly. Never copy a newer
public checkout wholesale over a private instance. For in-place upgrades from a remote, use
`bash bin/brain-sync.sh pull` and reconcile divergent histories manually; no force pushes.

## Uninstall

Agent-Brain writes nothing outside its checkout, the private state directory you chose and any
optional host hook you installed. To remove it:

```bash
# 1. Optional: remove host integrations
launchctl bootout gui/$(id -u)/com.agent-brain.pull 2>/dev/null || true   # if installed
git -C /path/to/private-instance config --unset core.hooksPath || true      # if set
# remove any ZCode/Claude/OpenCode adapter files you copied into your host config

# 2. Stop any runtime/bridge/n8n workers using the checkout
# 3. Keep or delete the private checkout and state directories (decide with the owner)
rm -rf /path/to/private-instance /path/to/private-state
```

If you created a private GitHub repository with `setup-private.sh`, delete it from GitHub
settings if no longer needed, and revoke any fine-grained token used for publishing. Deleting
the checkout does not delete remote history; remove the remote repository separately.

## Release checklist (maintainers)

1. All tests pass locally and all four CI workflows are green on `main`.
2. Update `CHANGELOG.md` and version references; check docs links.
3. Confirm no private data or secrets: `gitleaks git --redact --log-opts="--all" .` and the
   distribution structure checks pass.
4. Tag annotated `vX.Y.Z` and push the tag; create the GitHub Release with notes.
5. Verify `git archive vX.Y.Z` installs cleanly: extract to a new directory, `git init`, run
   `bin/doctor.py`, the five test commands and `examples/run-synthetic.py`.
6. Record CI run URLs in `docs/test-results.md` or the release notes.
