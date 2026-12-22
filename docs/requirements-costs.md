# Requirements and operating costs

## Local requirements

| Component | Required for | Requirement |
|---|---|---|
| Python | All local tools and runtime | 3.11 or newer; standard library only |
| Git | Canonical memory and all synchronization | Current supported release |
| Bash | Sync and installation scripts | Bash 3.2+ syntax is used; invoke with `bash` |
| GitHub CLI | Private bootstrap and publication privacy checks | Authenticated `gh`, scoped to the private repository |
| Gitleaks | Operational publication | v8 with `git` and `dir` commands; CI uses v8.24.2 pinned by digest |
| macOS launchd | Optional pull scheduler | macOS only; not required by the core system |
| n8n | Optional scheduling | Node types used by the supplied workflows; verify your n8n version before import |
| HTTPS reverse proxy | Optional WhatsApp webhook | TLS, request/body limits, timeouts and log redaction |
| Meta/WhatsApp app | Optional messaging | Owner-approved app, recipient, template and credentials |

Docker is not a runtime dependency. CI uses it only for the pinned Gitleaks scan.

## Data and execution limits

- Project registry: 1 MB.
- Individual source/config/Markdown input: 1 MB unless a tighter rule applies.
- Session log: 64 KiB per file; 10 recent logs are loaded by the local reader.
- Evidence catalog: 1,000 records and 4 MB serialized source data.
- External snapshot: 1 MiB per JSON file; text item: 65,536 characters.
- Provider response: 2,000,000 bytes; default timeout: 60 seconds, configurable from 1–300.
- Webhook body: 1 MiB; feedback text: 4,096 characters; read timeout: 10 seconds.
- SQLite state and selection files must be owner-only and outside the checkout.

Evidence is serialized in memory; these are bounds, not a streaming architecture. Keep the canonical checkout and state on reliable disks with backups.

## Cost model

The core tools, simulated provider and local tests incur no API charges. Actual costs depend on the owner's choices:

- **GitHub:** private repository and Actions plan, minutes and storage. Review current account pricing and limits.
- **AI provider:** input/output tokens, reasoning or other charges. Configure `verified_price_table` in minor currency units per million tokens and a hard monthly reservation limit. Confirm the byte-based input bound and all provider surcharges before enabling.
- **n8n:** self-hosting compute, disk, backups and maintenance, or the hosted plan chosen by the operator.
- **WhatsApp/Meta:** applicable template/message pricing, app operation and HTTPS ingress.
- **Operations:** secret storage, TLS, monitoring, backups and human review time.

No paid API, real message or external infrastructure was used for the synthetic audit. The monthly budget is a reservation guard, not a provider-side spending cap or a guarantee against billing discrepancies. Uncertain charges remain reserved until independently reconciled.

## Evidence retention

Retain Git history, runtime backups, provider receipts, delivery IDs and test evidence according to the owner's privacy and accounting policies. Do not place secrets or runtime databases in the public template. Redact provider payloads and webhook query strings from logs.
