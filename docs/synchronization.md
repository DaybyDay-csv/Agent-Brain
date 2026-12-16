# Synchronization

Use a private operational clone with authenticated Git, Bash, Python 3 (installers), and Gitleaks v8 supporting `git` and `dir` commands. Set BRAIN_ROOT, BRAIN_BRANCH (main), BRAIN_REMOTE (origin). Run scripts with bash; executable bits are not required.

`bash bin/brain-sync.sh pull` fetches and fast-forwards clean canonical checkouts; divergent histories or dirty files are preserved and require manual reconciliation. `status` fetches and reports behind/ahead counts. `publish` publishes already committed, reviewed changes only, requires secret scanning and verifies remote SHA. No force pushes, automatic staging or automatic conflict resolution. Review every outgoing commit for private data; scanners cannot detect all secrets or personal data. Use a private remote and branch protections. Git rejects non-fast-forward races; retry only after reconciliation.

For parallel work use separate branches/worktrees and integrate reviewed changes into the canonical checkout. Do not edit the same checkout simultaneously. Remote agents use expected-head checks via their connector. macOS installer enables pull-only refresh every 120 seconds (BRAIN_PULL_INTERVAL configurable); uninstall with `launchctl bootout gui/$(id -u)/com.agent-brain.pull` and remove its plist. The ZCode command installer refuses to overwrite existing commands; actual host command support must be verified. No startup hook is installed automatically. Linux users can configure a pull-only scheduler manually.

The original plugin-dependent adoption mode is intentionally omitted: reconcile local drafts manually. Scripts are not yet runtime validated.
