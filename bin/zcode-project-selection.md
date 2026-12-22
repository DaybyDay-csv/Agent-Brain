# Local coding-agent adapter (ZCode / OpenCode)

Configure the private checkout, canonical branch, workspace keys and a separate owner-only state file for each session. Read `AGENTS.md`, `docs/agent-protocol.md` and `docs/agent-configuration.md`.

At session start, synchronize when appropriate, resolve the real working directory (including symlinks) and select a unique project:

```bash
python3 bin/brain.py select PROJECT_ID_OR_ALIAS --session SESSION_ID --state /private/session.json
python3 bin/brain.py select --workspace-key WORKSPACE_KEY --session SESSION_ID --state /private/session.json
python3 bin/brain.py read --state /private/session.json
```

Natural-language context may guide the agent, but it must resolve to an exact registered ID, name, alias or unique workspace key before writing. Unknown, conflicting or ambiguous destinations require confirmation. Do not reuse stale selection across independent sessions. Subagents inherit scope without changing parent state.

Record start/change/close with `brain.py log`. Keep implementation in the project's own repository and shared context in the private Brain. Review and commit explicitly; publish only through the guarded sync path with authorization.

`install-zcode-command.sh` installs a command document, not a startup hook. Host-specific slash-command behavior must be tested. Manual morning/midday/evening reviews do not schedule or send messages; simulations never write operational memory.
