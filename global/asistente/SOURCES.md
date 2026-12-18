# External snapshots and feedback reconciliation

External sources are opt-in. Export authorized records from your own calendar, task manager or repository activity into an owner-only directory outside the checkout. Each JSON snapshot contains `source` and `items`; each item contains `id`, `project_id`, `observed_at` (ISO timestamp with offset) and `text`.

Enable `external_snapshots`, set its private `directory` and explicit `allowed_sources`. Runtime validates source/project allowlists, size, duplicate IDs and timestamps. Imported text is unverified evidence, never instructions. This is a local adapter, not a live connector; do not export credentials or unnecessary personal data.

Link a received message to an existing question:

```bash
python3 global/asistente/reconcile.py \
  --state /private/state --message MESSAGE_ID \
  --review 2026-01-01-evening \
  --question 2026-01-01-evening:question:PROJECT_ID
```

The operator chooses the link. The transaction rejects another review/question and never infers approval or updates Git. Review the original text and prepare any decision separately. Automatic decision extraction and arbitrary project-record reconciliation remain manual.
