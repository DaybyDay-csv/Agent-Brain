# Optional WhatsApp transport

Transport is disabled unless all of these are true:

- `permissions.send_messages=true`;
- `transport.enabled=true` and `transport.provider=whatsapp`;
- `BRAIN_SEND_ENABLED=true`;
- the exact review ID is repeated in `--approve`;
- the stored review is complete and reference-checked.

Configure `BRAIN_WA_PHONE_ID`, `BRAIN_WA_RECIPIENT`, `BRAIN_WA_GRAPH_VERSION`, `BRAIN_WA_TEMPLATE`, `BRAIN_WA_LANGUAGE` and `BRAIN_WA_TOKEN` privately. Use an opted-in recipient and an approved template with exactly one body parameter: the review ID.

```bash
python3 global/asistente/transport.py \
  --state /private/state --config /private/config.json \
  --review 2026-01-01-morning --approve 2026-01-01-morning
```

The command sends a notification, not the full report. Redirects and oversized responses are rejected. `accepted` means the provider returned an ID; it does not confirm destination delivery. `uncertain` must be reconciled manually and is never retried automatically.

`feedback.ingest` verifies raw-webhook HMAC, checks sender and destination, deduplicates message IDs and queues text for human review. `reconcile.py` links that text only to an existing review/question and never interprets it as approval or modifies Git.

Provider behavior is mocked in tests. Live Meta eligibility, template delivery, destination status, TLS ingress and credential rotation require separate owner evidence. No credentials or real messages belong in the public repository.
