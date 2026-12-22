# Security audit

Date: 2026-12-17. Scope: public distribution, local operational tools, runtime boundaries, synchronization, update path and optional integrations. This is a repository self-audit, not an independent certification or live infrastructure assessment.

## Initial evidence

- Audit baseline: `145eb673d89f80c7d997dbbc2ffc5540e2961221` (111 commits).
- GitHub Actions security run `49938521213` scanned all 111 commits with Gitleaks v8.24.2 and reported no leaks.
- Clean-install run `49938521092` passed the previous smoke suite. Its three reports were empty, `PARTIAL` inventories, not production acceptance.
- Public structure contained an empty registry and template-only `brain/`. No operational database or credential files were accepted by CI.
- Recent workflow runs listed at audit start were green; no failed runs appeared in the API result. Their limited coverage was not treated as proof of correctness.

## Findings and corrections

| Priority | Finding | Correction and evidence |
|---|---|---|
| High | Runtime always emitted `PARTIAL`; writer required `VERIFIED`, so the implemented flow could not connect. | Explicit source coverage and eligible statuses; writer consumes a stored completed review. `test_writer.py`, synthetic E2E. |
| High | Failed/partial reviews could reach notification transport. | Transport now requires complete, reference-checked eligible reviews plus config/environment/exact approval gates. `test_transport.py`. |
| High | Recovery abandoned a run but offered no safe retry; uncertain provider charges could be followed by another paid call. | Atomic attempts, explicit retry and provider reconciliation. New paid reservations fail while any charge is uncertain. `test_runtime.py`, `resolve_spend.py`. |
| High | Project selection existed only as prose, and tampered session state could influence log paths. | Deterministic CLI, owner-only state, strict session IDs, destination checks and per-log locks. `test_onboarding.py`. |
| High | Operational publication depended on destination trust. | Existing GitHub visibility/single-push-destination guard retained and tested against local remotes with simulated tools; public destination and scan failure block push. `test_sync.py`. |
| Medium | SQLite initialization and same-run/budget races could fail or overspend. | WAL initialization retry, busy timeout, `BEGIN IMMEDIATE`, unique runs and atomic monthly sums. Concurrent tests. |
| Medium | Provider redirects, unlimited responses, missing usage and unvalidated output weakened boundaries. | HTTPS host allowlist, no redirects, 2 MB cap, required usage, strict report/evidence schemas and project matching. `test_provider.py`, `test_evidence.py`. |
| Medium | Model output could include approval or unknown fields. | Exact fields for facts/recommendations/questions; stable question IDs; no approval channel. Human semantic review remains mandatory. |
| Medium | Webhook malformed structures and feedback linkage were insufficiently constrained. | Robust payload validation, HMAC, sender/destination allowlist, dedup and exact review/question linkage. `test_feedback.py`, `test_reconcile.py`. |
| Medium | Template update could touch memory, follow destination symlinks or import local artifacts. | Allowlist, tracked-only Git sources, artifact filters, symlink rejection, no operational files/deletes/push. `test_update.py`. |
| Medium | CI actions used old revisions and Gitleaks used a mutable tag. | Checkout v7.0.1 and setup-python v7.1.0 pinned to commits; Gitleaks v8.24.2 pinned to the observed image digest, with no network/read-only root/capability restrictions. |
| Medium | Documentation claimed pending or completed behavior inconsistently with code. | Rebuilt contracts, tasks and 11-phase evidence; explicit simulated/live separation. |

## Prompt-injection resistance

Trusted prompts are read from the pinned canonical revision. Project documents, logs, snapshots, previous reports, inbound messages and model output are payload, not authorization. The provider receives no shell, Git-write or messaging tool. Output validation rejects unknown fields and cross-project/invented references. Writer and transport require independent human/operator gates.

This reduces accidental instruction-following risk; it does not prove a model cannot be manipulated into producing misleading text. Human semantic review, minimal source access and data redaction remain necessary. Never put secrets into evidence sent to a provider.

## Privacy and permissions

- Runtime state must be outside the repository, owned by the current user and inaccessible to group/others. Database files are created through `umask 077`.
- External snapshots must be outside the checkout and owner-only. Symlinks and oversized records are rejected.
- Git publication checks one supported GitHub push URL and authenticated private visibility. Manual pushes and connector writes outside the script need equivalent controls.
- CI tokens have `contents: read`; checkout credentials are not persisted.
- No real credential, private project record or paid endpoint is needed by the test suite.

## Residual risks

- Secret scanners do not recognize every private or personal fact. Review outgoing content and repository access.
- Local Git configuration, host integrity, trusted prompts and operator configuration are trusted. A compromised host or malicious administrator is outside this protection.
- Visibility can change between pre-push check and push; Git/connector paths outside the script can bypass it. Incident response is in `recovery.md`.
- The loopback servers require deployment-specific connection limits, TLS and network controls. Container loopback is not a public security boundary.
- Provider privacy, billing, tokenizer and reasoning behavior must be reviewed independently. Local budget reservations are not provider-side caps.
- SQLite is single-host. Backup, restoration and multi-host coordination require operational controls.
- New CI and live integration evidence is tracked in `test-results.md`; offline green tests do not certify production security.
