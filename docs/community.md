# Community and launch material

All external communication is **prepared, not sent automatically**. Maintainers review each
post or message and choose where it belongs. Do not spam, cross-post identically, or ask for
stars, forks or reviews. Report real results only; no invented adoption numbers or testimonials.

## What Agent-Brain is (one paragraph)

Agent-Brain is a Git-backed shared memory and operating protocol for humans and AI coding
agents. It gives interchangeable agents a deterministic way to select a project, read its
objectives, decisions and blockers, record evidence in session logs, run morning/midday/evening
reviews with explicit human approval gates, and publish only reviewed, scanned changes. It is
MIT-licensed, uses only Python's standard library and Bash, and includes an offline synthetic
demo plus 61 tests.

## Demonstrable results (no external accounts needed)

| Claim | Evidence in this repository |
|---|---|
| Works offline with no credentials | `python3 examples/run-synthetic.py --target /tmp/agent-brain-demo` (see `docs/demo.md`) |
| 61 offline tests pass | `docs/test-results.md`, GitHub Actions workflows |
| Deterministic project selection and memory | `bin/brain.py`, `bin/test_onboarding.py` |
| Duplicate cycles blocked, budget retained | `global/asistente/test_runtime.py`, `test_recover.py` |
| Secret scanning and structure checks | `.github/workflows/security.yml` |
| Reproducible benchmark vs manual workflow | `benchmarks/README.md`, `benchmarks/results/2026-12-22.json` |

Do not claim live provider, n8n or WhatsApp validation: those gates remain open (see
`docs/limitations.md`).

## Where it fits (and where it does not)

- **Claude Code users**: `.claude/commands/`, `.claude/skills/agent-brain/` and hooks give
  slash-command workflows and a session-start orientation. `docs/claude-code.md`.
- **OpenCode / ZCode / other coding agents**: `AGENTS.md`, `bin/zcode-project-selection.md`,
  `bin/chatgpt-project-selection.md`, `bin/brain.py`, `docs/agent-configuration.md`.
- **Teams running several agents on one codebase**: registry, isolated per-session logs,
  non-force publish and trust boundaries.
- **MCP / agent infrastructure communities**: Agent-Brain is the memory/protocol layer; it is
  provider-neutral and does not require an MCP server. An MCP wrapper is a natural contribution.
- **Not a fit**: hosted virtual memory, real-time knowledge graph, autonomous task execution or
  anything needing private credentials to evaluate.

## Launch drafts

### Hacker News / Show HN (short, factual)

> **Show HN: Agent-Brain – Git-backed memory for multiple coding agents**
>
> I keep losing project context between AI coding sessions and between agents. Agent-Brain is
> a small MIT-licensed protocol and CLI that keeps project memory in Git and gives any agent
> a deterministic way to select a project, read objectives/decisions/blockers, log evidence and
> publish reviewed changes. It uses only Python's stdlib and Bash; there is a synthetic offline
> demo (`examples/run-synthetic.py`) and 61 tests. It is an offline production candidate — live
> model/n8n/WhatsApp integrations are explicit opt-in gates, not enabled by default. Feedback on
> the protocol and trust boundaries is welcome.

### Reddit (r/ClaudeAI, r/opensource, r/LocalLLaMA — tailor to the subreddit's rules)

> **I built a Git-backed project memory protocol for interchangeable coding agents**
>
> Sharing an MIT-licensed tool I use to stop re-explaining project context to every new agent
> session. Project docs live in `brain/<project>/`, a small CLI (`bin/brain.py`) selects the
> project, reads memory and appends session logs, and a runtime runs morning/midday/evening
> reviews with human approval before anything is written. It works with Claude Code (commands,
> skill and hooks included) and any agent that can run shell commands; no vendor lock-in.
> You can try the full two-project demo offline in about a minute: `python3
> examples/run-synthetic.py --target /tmp/agent-brain-demo`. Docs, tests and limitations:
> <repo URL>. I'd especially value feedback on the trust boundaries and what would make it
> useful for your multi-agent setup.

### Claude Code users (Discord/forum/docs comment)

> Agent-Brain ships a Claude Code adapter: `CLAUDE.md`, ten `/brain-*` commands, an
> `agent-brain` skill and two hooks (session-start orientation and a Bash guard against
> force-pushes). It does not depend on Claude only — the same CLI works for other agents. If
> you switch between Claude Code and another coding agent on the same repo, this keeps one
> Git-backed project memory for both: <repo URL>. Offline demo: `python3
> examples/run-synthetic.py --target /tmp/agent-brain-demo`.

### OpenCode / ZCode communities

> Agent-Brain has host adapters for OpenCode/ZCode (`bin/zcode-project-selection.md`,
> `bin/install-zcode-command.sh`) plus the shared AGENTS.md contract and registry CLI. It could
> use testing from people running those hosts daily — see docs/agent-configuration.md and the
> `good first issue` labels.

### MCP / agent-protocol communities

> Agent-Brain is a provider-neutral memory/protocol layer with a deterministic CLI and explicit
> trust boundaries. It does not require MCP today; an MCP wrapper exposing select/read/log/cycle
> without write tools is a listed contribution idea. If you build agent tooling, feedback on the
> protocol shape is welcome: <repo URL>.

## Feedback loop

- Use the **Usage feedback** issue template on GitHub (no private data).
- For security reports follow `SECURITY.md`; do not file public issues.
- Maintainers triage `good first issue` labels and answer within a few days.

## Identifying candidate users or collaborators

Look for maintainers who already run more than one coding agent, or teams documenting
"context hand-off" pain in public issues. Do not scrape private data or mass-message. Prepare a
personalized note that names the specific problem observed in their public work and offers a
concrete experiment (for example: "try the offline demo and the `brain.py` CLI on one of your
repos"). Keep any candidate list in the private operational Brain, not in this repository.
