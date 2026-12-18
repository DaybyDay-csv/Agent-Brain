# Recovery and rollback

## 1. Stop and preserve evidence

Disable n8n schedules and any pull/review workers before recovery. Do not delete SQLite files, Git refs, provider receipts or logs. Back up state while workers are stopped:

```bash
python3 - <<'PY'
import sqlite3
source = sqlite3.connect('/private/runtime/runtime.sqlite')
backup = sqlite3.connect('/private/runtime-backup.sqlite')
source.backup(backup)
backup.close()
source.close()
PY
```

Use a new backup path and owner-only permissions. Preserve the current Git SHA and configuration revision.

## 2. Duplicate or successful run

A successful date/phase is immutable. Inspect its stored report instead of deleting the run or forcing a retry. A repeated scheduler invocation should be treated as a duplicate, not as a new business day.

## 3. Interrupted `reserved` run

After stopping every worker:

```bash
python3 global/asistente/recover.py \
  --state /private/runtime --review 2026-01-01-morning \
  --confirm-workers-stopped
python3 global/asistente/runtime.py morning \
  --config /private/config.json --state /private/runtime \
  --now 2026-01-01T07:00:00+00:00 --retry
```

`--now` is intended for synthetic reproduction. Omit it for a real same-day retry. The retry increments the attempt; it does not erase the interrupted attempt or its spend.

## 4. Model failure or uncertain charge

A timeout, invalid response or validation failure retains the worst-case reservation as `uncertain` and blocks every new paid reservation. Check the provider's request log and invoice before doing anything else.

Once workers are stopped and the actual charge is independently known:

```bash
python3 global/asistente/resolve_spend.py \
  --state /private/runtime --reservation 2026-01-01-morning \
  --actual-minor 0 --confirm-workers-stopped --confirm-provider-reconciled
```

Use the actual minor-currency amount, including a nonzero amount when the provider charged despite the failure. For attempt 2 and later, pass the reservation suffix, for example `2026-01-01-morning#2`.

After reconciliation, inspect the failed report and use `runtime.py ... --retry`. If the previous charge remains uncertain, a new paid reservation is rejected. A simulated retry remains free. Never resolve a charge merely to unlock the budget.

A missing API key detected during preflight removes only that immediate reservation because no request was attempted. This is not a general refund mechanism.

## 5. Budget block

A `budget_blocked` report has no reservation. Verify the price table and existing spend. Raise the monthly limit only with owner approval, or use the simulated/basic mode. Retry explicitly; do not change the period or delete spend to bypass the cap.

## 6. Git divergence or failed publication

1. Keep the local checkout and record its SHA.
2. Fetch and inspect both histories. Use a separate worktree for reconciliation.
3. Preserve both contributions; never force-push shared history.
4. Run tests, privacy review and `brain-sync.sh publish` again.

If the destination became public, stop publication, assume the already pushed content may be exposed, rotate affected credentials and follow the organization's incident process. The pre-push visibility check cannot eliminate all race conditions or manual pushes.

## 7. Uncertain message delivery

`uncertain` means the provider outcome is unknown. Reconcile the provider request ID/logs before any new send. There is no automatic retry or delivery-status processor. `accepted` is only a provider receipt, not proof that the recipient received the message.

## 8. Roll back a template update

The updater requires a clean checkout and never commits. Review `git diff` and `git status`. Restore changed tracked files from the prior commit with Git and remove only newly added files identified in the update output. Do not run a broad `git clean`: it could delete private operational files. The updater does not delete upstream-removed files automatically.

For a deployed rollback, disable schedules and transport, restore the last approved code/config/state backups, run diagnostics and synthetic tests, and resume the previous approved process without duplicating reviews or deliveries.

## 9. Disaster recovery

Create a fresh private clone, restore the owner-only runtime backup and external configuration through the secret store, verify repository visibility and run `python3 bin/doctor.py` plus the offline suite. Reconcile the last canonical Git SHA with runtime reports before enabling schedules. Missing state must be reported as missing history, not silently treated as a first run.
