# Production activation checklist

This checklist is intentionally not pre-approved. Record dated evidence for each item in the private operational instance.

## Repository and ownership

- [ ] The operational repository is independently verified `PRIVATE`; the public template contains no real records.
- [ ] Owner, reviewers, collaborators and least-privilege credentials are documented.
- [ ] Canonical branch protection and non-force rules are enabled.
- [ ] A license appropriate for the intended distribution has been chosen by the owner.
- [ ] Initial commit, template source revision and rollback revision are recorded.
- [ ] Git history and outgoing changes passed secret scanning and human privacy review.

## Installation and agents

- [ ] Clean archive installation succeeded on the target host with Python 3.11+.
- [ ] `python3 bin/doctor.py` and the complete offline suite passed.
- [ ] Two synthetic projects were registered and two independent agents selected/read/wrote the intended projects.
- [ ] Ambiguous, conflicting and unknown project selection fail closed.
- [ ] Parallel work uses separate worktrees and session files; no shared-selection writes occur.
- [ ] Synchronization, divergence reconciliation and publication were tested in a private test repository.

## Runtime and state

- [ ] Config and SQLite state are outside the checkout, owner-only and backed up.
- [ ] Timezone, schedules and review dates agree across runtime and n8n.
- [ ] All required project/global sources show the expected coverage; gaps are understood.
- [ ] Morning, midday and evening reports were reviewed; no simulated output was mistaken for analysis.
- [ ] Duplicate runs, concurrent reservations, interruption, retry and state restoration passed.
- [ ] Evening writer accepts only the reviewed SHA and never self-commits or self-publishes.

## Paid provider (if enabled)

- [ ] Provider privacy, retention, region and data-processing terms are approved.
- [ ] Endpoint and host allowlist are correct; redirects are not required.
- [ ] Model name, currency, current price expiry and all token/reasoning charges are verified.
- [ ] Byte-based input bound is validated for the selected tokenizer/provider.
- [ ] A small live test reconciled actual usage and spend without exposing sensitive data.
- [ ] Timeout and uncertain-charge recovery were rehearsed; no blind retries occur.
- [ ] Monthly reservation limit and owner approval are recorded.

## n8n (if enabled)

- [ ] The supplied workflow imported successfully and node versions are compatible.
- [ ] Workflows remained inactive during manual preview and acceptance.
- [ ] Bridge token is random, stored as a protected credential and not present in workflow JSON/logs.
- [ ] Bridge is reachable only through the intended private network path; no public loopback exposure exists.
- [ ] Automatic retries are disabled; duplicate behavior was tested.
- [ ] n8n execution evidence distinguishes runtime success, provider success and destination delivery.

## WhatsApp (if enabled)

- [ ] Recipient opt-in, dedicated app, template and test environment are approved.
- [ ] Configuration, environment and exact-review approval gates are enabled independently.
- [ ] TLS proxy enforces limits and redacts query strings/bodies; webhook signatures and sender/destination were tested live.
- [ ] A real template notification was reconciled from provider acceptance to destination status manually.
- [ ] Inbound feedback links only to the intended review/question and is never interpreted as approval.
- [ ] Uncertain delivery and credential rotation/rollback were rehearsed.

## Go-live

- [ ] Seven consecutive days of shadow operation were compared against the previous approved process.
- [ ] Discrepancies, missing sources, spend and human overrides are resolved or explicitly accepted.
- [ ] Staged cutover owner, date, scope and rollback trigger are approved.
- [ ] Paid calls, Git writes and messaging are enabled one at a time, not by a blanket switch.
- [ ] Monitoring, backup restoration, revocation and rollback owners are ready.
