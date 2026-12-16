# Local coding-agent adapter (ZCode / OpenCode)

Configure BRAIN_ROOT, canonical branch, workspace mappings and a session-specific state location. A future installer may wire this into startup hooks; until installed, invoke manually.

At session start, synchronize Brain, resolve the real working directory (including symlinks), and follow docs/agent-protocol.md. Do not reuse stale selection from another session. Persist canonical project ID, optional subproject, session ID and selection status in local session state; verify the saved state. Subagents inherit scope without modifying parent state. Announce the selected project before other visible progress messages. If state cannot be saved, disclose that selection is not activated.

Suggested command interface (contract, not yet implemented): `/brain` shows state, `/brain open <id>` selects a verified project, `/brain morning`, `/brain midday`, `/brain evening` run global review procedures without changing selection. Manual reviews do not schedule or send messages; simulations are read-only.

Use the project's own repository for code and the Brain for shared memory. Follow AGENTS.md for publishing and conflict handling.
