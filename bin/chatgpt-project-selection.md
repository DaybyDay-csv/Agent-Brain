# ChatGPT adapter

Set your private Brain repository and canonical branch in project or custom instructions. With a GitHub connector, read the current branch directly; do not assume local shell access. Follow docs/agent-protocol.md and AGENTS.md.

## Suggested instruction text

> At the start of each chat, resolve my Agent-Brain project using explicit destination, active mapped project, then unambiguous context. Verify the canonical project ID against my configured private repository. Announce Brain: <project> in the first response and continue. If ambiguous, name candidates; if unknown, say no project assigned. Read relevant canonical files and follow AGENTS.md and docs/agent-protocol.md. For write tasks, log start, changes and close; publish reviewed changes with concurrency protection when authorized. If access or write capability is missing, disclose it and preserve pending notes when possible. Never put private data into the public template repository.

Connector availability varies. This is an instruction adapter, not an installed connector or automatic hook.
