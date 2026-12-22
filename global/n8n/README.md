# n8n automation

Both workflows ship **inactive**:

- `Brain-Cycles.json` is a disconnected safe preview. It performs no private read, paid call, Git write or message.
- `Brain-Cycles-Bridge.json` contains three schedules and an authenticated HTTP Request to the private runtime bridge.

Import the intended workflow in a private test environment, set the same IANA timezone as the runtime and inspect every node before activation. Store the bridge token in an n8n Header Auth credential named `Authorization: Bearer <secret>`; never hardcode it in workflow JSON. Disable automatic retries and keep timeout above the runtime's worst-case duration.

## Pipeline contract

Schedule → persistent run reservation → explicit sync → immutable Git evidence → optional authorized snapshots → budget reservation → provider → strict evidence validation → persisted review → separately approved evening writer → separately approved transport.

A missing source produces `PARTIAL`; failed/partial reviews are ineligible for writer or transport. A successful HTTP response can still contain a domain status requiring inspection. Provider acceptance and destination delivery are separate states.

## Messaging

WhatsApp is optional and not wired into these workflows. Follow `../asistente/WHATSAPP.md` and `WEBHOOK.md`. Do not assume n8n can inject messages into a ChatGPT chat; use the available chat output or an explicitly configured transport.

The workflow JSON was structurally validated and the bridge was tested through real loopback HTTP. Actual n8n import, node compatibility, credentials, scheduling and deployment networking remain live acceptance gates.
