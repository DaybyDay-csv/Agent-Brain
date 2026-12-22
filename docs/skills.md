# Skills collection and audit

Agent-Brain publishes skills only after an originality, license, privacy and portability audit.

## Audit criteria

A skill is publishable only if all of these hold:

1. Original work or a license compatible with the repository's MIT license.
2. Generalizable value: the workflow is useful outside our private infrastructure.
3. No private data: no client names, credentials, internal URLs, personal data or business logic.
4. No dependency on internal services, local-only paths or proprietary accounts.
5. Installable and usable independently, with instructions that do not assume the author's machine.
6. No automatic paid calls, external side effects or unsafe default permissions.

## Published in this repository

| Skill | Path | License | Dependencies |
|---|---|---|---|
| `agent-brain` | `.claude/skills/agent-brain/SKILL.md` | MIT (repository) | Python 3.11+, Git, Bash; optional private checkout |

`agent-brain` teaches an agent to operate any Agent-Brain checkout: deterministic project
selection (`bin/brain.py select`), reading memory (`read`), recording session events (`log`),
running daily cycles and publishing safely. It contains no private data and works in Claude Code
(`.claude/skills/`), and can be copied as a directory into other hosts that support
`SKILL.md` skills.

## Local collection audit result (2026-12-22)

Reviewed the skill collections available on the author's workstation across ZCode,
agents, and Claude Code (about 199 entries total). Findings:

- 0 entries provided an explicit `LICENSE`/`COPYING` file.
- The majority are business- or client-specific operating guides, or adapters tied to private
  workflows and accounts, so they fail criteria 2, 3 or 4 and are not published.
- A minority are generic tool guides; without an explicit compatible license they fail criterion 1
  and are not redistributed. They remain local-only and are not copied into this repository.
- No private names, content or paths from that collection are reproduced here.

Only the original `agent-brain` skill passes the audit and is published.

## Using the skill elsewhere

Claude Code discovers it automatically from `.claude/skills/agent-brain/SKILL.md`. For another
host that reads `SKILL.md` directories, copy the folder from a checkout:

```bash
cp -R .claude/skills/agent-brain ~/.config/<host>/skills/agent-brain
```

The skill itself is a thin guide over the stable CLI; it does not embed host-specific scripts.

## Feedback and removal

If you believe a published skill infringes a license or privacy rule, open an issue or follow
[SECURITY.md](../SECURITY.md) for sensitive reports. Confirmed issues are removed promptly.
