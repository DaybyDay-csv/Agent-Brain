# Synchronization and template updates

Use a private operational clone with Git, Bash, Python 3.11+, authenticated GitHub CLI and Gitleaks v8. Set `BRAIN_ROOT`, `BRAIN_BRANCH` (default `main`) and `BRAIN_REMOTE` (default `origin`) only when needed.

```bash
bash bin/brain-sync.sh status
bash bin/brain-sync.sh pull
bash bin/brain-sync.sh publish
```

- `status` fetches the canonical ref and reports dirty files and ahead/behind counts.
- `pull` fast-forwards a clean canonical checkout. Dirty files and divergent histories are preserved for manual reconciliation.
- `publish` handles already committed changes only. It requires one supported GitHub push URL, authenticated private visibility and successful Gitleaks `git` and `dir` scans. Push is non-force and the remote SHA is verified afterwards.

Secret scanning is not a privacy audit. Review every outgoing commit. Manual pushes and connector writes outside this script require equivalent expected-head, visibility and non-force controls.

Use separate branches/worktrees for parallel implementation. Do not edit the same checkout concurrently. A per-common-directory sync lock prevents overlapping script runs; inspect a stale lock before removing it.

The macOS installer configures pull-only refresh every 120 seconds (`BRAIN_PULL_INTERVAL` configurable, minimum 30). It requires target-host validation. Uninstall with `launchctl bootout gui/$(id -u)/com.agent-brain.pull` and remove its plist. Linux users can configure their own pull-only scheduler. No automatic publication or startup hook is installed.

## Template updates

Review the public source revision and keep the private target clean:

```bash
python3 bin/update-template.py --source /path/to/public-Agent-Brain --confirm-private --dry-run
python3 bin/update-template.py --source /path/to/public-Agent-Brain --confirm-private
```

The updater considers only allowlisted code, CI, docs, examples, templates, prompts and n8n files. A Git source contributes tracked files only; archives are filtered for artifacts. Symlinks are rejected. `index.jsonl`, real project directories, global operational memory, configuration and state are preserved. Removed upstream files are not deleted automatically.

Review the resulting diff, test the private instance, then commit and publish explicitly. To roll back, follow `recovery.md`; avoid broad `git clean` commands that could remove private records.
