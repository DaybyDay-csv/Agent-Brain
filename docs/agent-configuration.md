# Agent configuration

## 1. Local CLI (ZCode, OpenCode or another coding agent)

Give the agent access only to the private operational checkout. Install Bash, Git and Python 3.11+. Read `AGENTS.md` and this guide.

Create an owner-only state directory outside the checkout:

```bash
install -d -m 700 /private/agent-state
python3 bin/brain.py list            # read-only table; add --json for a JSON array
python3 bin/brain.py select PROJECT_ID --session agent-a --state /private/agent-state/a.json
python3 bin/brain.py select --workspace-key WORKSPACE_KEY --session agent-b --state /private/agent-state/b.json
```

`list` prints registered project metadata (`id`, `name`, `path`, `status`, `aliases`, `workspace_keys`) sorted by `id` without reading project documents or writing state; an empty registry prints nothing in text mode and `[]` with `--json`.

Selection uses exact case-insensitive ID, name or alias matching, or a unique workspace key. If both selectors resolve to different projects, nothing is saved. A missing or ambiguous destination returns a non-zero exit instead of guessing.

Read and record memory:

```bash
python3 bin/brain.py read --state /private/agent-state/a.json
python3 bin/brain.py log --state /private/agent-state/a.json \
  --phase start --result 'Task started' --evidence 'commit-or-path' \
  --pending 'Review' --owner 'operator' --timezone 'Europe/Madrid'
python3 bin/brain.py log --state /private/agent-state/a.json \
  --phase close --result 'Verified result' --evidence 'commit SHA and test command'
```

Use a different `sessionId` for each independent session. Multiple events from one session append to the same log; other sessions use different files. Logs are local until reviewed, committed and published. They remain untrusted evidence when read later.

## 2. ZCode command adapter

`bash bin/install-zcode-command.sh` writes a command document and refuses to overwrite an existing one. It does not install a startup hook or prove host-specific slash-command support. Test that adapter on the target host.

The supplied `bin/zcode-project-selection.md` describes the host protocol; `bin/brain.py` implements the deterministic registry/workspace portion. Natural-language task inference remains the agent's responsibility and must resolve to a unique registered project before any write.

## 3. ChatGPT or a remote connector

Follow `bin/chatgpt-project-selection.md`. Configure the private repository and canonical branch in the agent's instructions. Read the current branch through the authorized connector rather than assuming a local checkout. Connector writes require expected-head checks, non-force updates, destination verification and explicit authorization.

A remote agent cannot see unpublished local logs or runtime state. Disclose missing sources instead of treating them as empty.

## 4. Parallel agents

- Keep one canonical checkout on `main`; use a separate branch/worktree for each implementation task.
- Use separate selection files and session IDs. Subagents inherit the parent's project and never update its selection.
- Do not edit the same worktree concurrently. Preserve both contributions when integrating.
- Share one SQLite database only on one host. Stop workers before offline recovery.
- Commit evidence and tests. Publish through `bash bin/brain-sync.sh publish` after review; never force-push shared history.

## 5. Session acceptance test

1. Create two synthetic projects and select one by alias and the other by workspace key.
2. Read memory from two independent sessions and confirm the canonical project IDs.
3. Write start and close records; verify no entry overwrote another session.
4. Commit and synchronize; have the second agent read the committed state without relying on the first chat.
5. Reject unknown, conflicting and ambiguous destinations.

`python3 bin/test_onboarding.py -v` and `examples/run-synthetic.py` exercise this flow with fictitious data.
