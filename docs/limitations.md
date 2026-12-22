# Known limitations

## Live integrations

- Real AI provider calls, n8n import/execution, Meta/WhatsApp delivery and live GitHub repository creation require owner credentials and were not exercised by the offline audit.
- The bridge was tested over real loopback HTTP with a synthetic runtime, not through a live n8n installation. WhatsApp provider behavior was mocked; webhook HMAC/storage was tested locally, not through Meta.
- Delivery-status webhooks are not implemented. `accepted` is not destination delivery and uncertain deliveries require manual provider reconciliation.
- External calendars/task systems are represented by explicitly authorized local JSON snapshots. No live source connectors are included.

## Semantics and coverage

- The simulated provider performs no semantic analysis. Reference validation proves that an ID exists for the same project, not that a claim is true.
- `COMPLETE` coverage means all configured required inputs loaded successfully. It cannot prove an external system is exhaustive or current.
- The evening writer only creates `global/DAILY/<date>.md`. It does not implement the broader arbitrary project/portfolio reconciliation described aspirationally in prompts.
- Previous reports are non-authoritative context. There is no automatic semantic conflict resolver or seven-day shadow evidence yet.

## Reliability and scale

- SQLite coordinates one host only. It is not a distributed queue, multi-host scheduler or replacement for canonical Git. High-throughput or multi-host production requires an external coordination design.
- Evidence is bounded but materialized in memory. Large portfolios may need pagination or a different evidence store.
- Provider token input bounds are byte-based and must be validated for the chosen tokenizer, reasoning and billing behavior. The budget is local, not a provider-side cap.
- The updater does not delete files removed upstream and does not migrate arbitrary user-modified code. Review every diff and test the update.
- The interactive bootstrap uses the current public template and requires live `gh`; for reproducible deployment, review and record the selected source revision.
- The macOS LaunchAgent installer and host-specific slash-command behavior require validation on the target host. No automatic startup hook is installed by the core runtime.

## Security and governance

- Gitleaks does not detect every secret, personal fact or sensitive business record. Human privacy review and destination access control remain mandatory.
- Local Git configuration, the host, trusted prompts and operator-approved config are trusted inputs. A compromised host or malicious configuration is outside the threat model's protection.
- The loopback bridge is not an internet-ready server. Containers and remote n8n require a separately secured TLS/network deployment.
- Seven-day shadow operation and staged production cutover remain pending. The repository is an offline production candidate, not a certified live deployment.
- The public distribution is MIT-licensed (`LICENSE`). The owner remains responsible for the terms and handling of any private operational instance and for third-party data it may contain.
- Claude Code commands, skills and hooks are validated structurally by `bin/test_distribution.py` (including the Bash force-push guard); live loading and hook execution must be confirmed in the target Claude Code version. Other hosts require analogous verification.
- The benchmark measures deterministic retrieval bytes and structural guards on a small synthetic fixture; it does not measure live model tokens, cost or agent behavior (see `benchmarks/README.md`).
