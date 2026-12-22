# Claude Code integration

Agent-Brain includes a native adapter for [Claude Code](https://code.claude.com/docs) while
keeping `AGENTS.md` as the provider-neutral contract. Nothing here depends on Claude: ZCode,
OpenCode, ChatGPT connectors and custom agents continue to use the same CLI, registry and
protocol.

## Mechanisms used

| Mechanism | Where | Purpose |
|---|---|---|
| `CLAUDE.md` | repository root | Always-on project brief: commands, layout, runtime modes and trust boundaries |
| Slash commands | `.claude/commands/brain-*.md` | Deterministic entry points for select/read/log, doctor, cycles, sync, onboarding, demo and tests |
| Skill | `.claude/skills/agent-brain/SKILL.md` | Model-invoked operating guide when the workspace contains an Agent-Brain checkout |
| Claude hooks | `.claude/settings.json` → `.claude/hooks/*.py` | `SessionStart` orientation (public template vs private instance) and `PreToolUse` Bash guard against force pushes and history rewriting |
| Git hooks | `.githooks/` + `bin/install-git-hooks.sh` | Optional local pre-commit secret/syntax checks and post-merge reminder |
| MCP | not included | The CLI is local, deterministic and needs no long-lived server; an MCP wrapper can be added without changing the protocol |

## Install

1. Open a **private operational checkout** in Claude Code. The public template also works for
   evaluation, but never store real project data there.
2. Optional local git hooks:

   ```bash
   bash bin/install-git-hooks.sh
   ```

3. Verify the checkout:

   ```bash
   python3 bin/doctor.py
   ```

4. Optionally review permissions in `.claude/settings.json` with `/hooks` inside Claude Code.

No MCP server, secret, account or paid service is required for this adapter.

## Commands

| Command | CLI executed |
|---|---|
| `/brain-select <project> --state PATH` | `python3 bin/brain.py select ...` |
| `/brain-read --state PATH` | `python3 bin/brain.py read --state ...` |
| `/brain-log --state PATH --phase start\|change\|close --result ... --evidence ...` | `python3 bin/brain.py log ...` |
| `/brain-doctor [--require-publish]` | `python3 bin/doctor.py` |
| `/brain-cycle morning\|midday\|evening --config ... --state ...` | `python3 global/asistente/runtime.py ...` |
| `/brain-sync pull\|status\|publish` | `bash bin/brain-sync.sh ...` |
| `/brain-new-project <id> "<name>" --confirm-private` | `python3 bin/new-project.py ...` |
| `/brain-setup-private` | `bash bin/setup-private.sh` |
| `/brain-demo [target]` | `python3 examples/run-synthetic.py --target ...` |
| `/brain-test` | unit, onboarding, sync, update and distribution suites |

Commands are instructions, not privileged code: they call the same public CLI that a human or
any other agent runs, with the same fail-closed validation.

## Hooks

- **SessionStart** (`.claude/hooks/session-start.py`): read-only. Reports whether the checkout is
  the public template or a private instance with registered projects, and points at the next
  command. It never writes, calls the network or fails the session.
- **PreToolUse Bash guard** (`.claude/hooks/guard-bash.py`): blocks `git push --force`,
  `--force-with-lease`, `--mirror`, `--delete`/`-f` and `git filter-branch`/`filter-repo`,
  matching the policy in `docs/synchronization.md` and `AGENTS.md`. It returns exit code 2 with
  a message; normal commands pass through.

The guard is a convenience against accidental destructive commands, not a security boundary.
Repository permissions, branch protection and the server-side rules remain authoritative.

## Context efficiency

- `CLAUDE.md` stays short and links to deeper documents instead of repeating them.
- The skill loads on demand; it does not duplicate the CLI help.
- Commands call deterministic scripts so the model does not re-derive registry lookups or paths.
- Session logs and selected memory live in the private checkout and are read through
  `bin/brain.py read`, so a new session resumes from Git rather than from chat history.

## Verification

```bash
python3 -c "import json; json.load(open('.claude/settings.json'))"
python3 .claude/hooks/session-start.py
echo '{"tool_input":{"command":"git push --force origin main"}}' | python3 .claude/hooks/guard-bash.py; echo "exit=$?"
python3 bin/test_distribution.py -v
```

`bin/test_distribution.py` checks that `.claude/settings.json` is valid JSON, that referenced
hook scripts exist, and that the command/skill files are present. Live host behavior (command
loading, hook execution) must be confirmed in the target Claude Code version.

## Compatibility

- Other agents: unchanged, via `AGENTS.md`, `docs/agent-protocol.md` and `bin/brain.py`.
- ZCode or OpenCode: continue to use `bin/zcode-project-selection.md` and `bin/install-zcode-command.sh`.
- ChatGPT or remote connectors: continue to use `bin/chatgpt-project-selection.md`.
- No Claude-only dependency exists in `bin/`, `global/asistente/` or the runtime.
