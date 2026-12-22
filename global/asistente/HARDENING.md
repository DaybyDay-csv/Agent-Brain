# Runtime hardening

Paid calls require an explicit HTTPS endpoint and exact hostname allowlist. Redirects are rejected. Prices must be finite, nonnegative, current and match model/currency; the monthly limit is a nonnegative integer in minor units. Reservations are atomic and actual usage is reconciled. Any uncertain charge blocks further paid calls until independently resolved.

State and snapshots are owner-only and outside the repository. Evidence is limited to 1,000 records and 4 MB; individual provider responses to 2 MB. Reports and model items use strict schemas and project-scoped evidence references. Approval is not a model field.

Same-run and budget writes use immediate SQLite transactions. WAL initialization retries concurrent startup. Interrupted runs require explicit recovery; uncertain spend requires provider reconciliation before another paid reservation.

CI actions are commit-pinned. Gitleaks is digest-pinned and runs without network, writable root filesystem or Linux capabilities. See `docs/security-audit.md` for evidence and residual risks.
