# Assistant runtime

Python 3.11+ standard library. Run from a private checkout after an explicit successful sync:

```bash
python3 global/asistente/runtime.py morning --config /private/config.json --state /private/runtime
```

Repeat for `midday` and `evening`. The state directory is created with owner-only permissions outside the repository. Each local date/phase has one successful review; retries create numbered attempts.

## Provider modes

- `model.provider: null`: emit a source inventory with `status: basic`; no AI draft or spend.
- `model.provider: simulated`: deterministic evidence references and questions, `status: simulated_human_review_required`; no semantic analysis, network or spend. See `config.simulated.json`.
- `model.provider: openai_compatible`: real provider call only when `permissions.paid_calls` is explicitly `true`.

For paid mode configure `routine`, HTTPS `endpoint`, exact `allowed_hosts`, token caps, nonnegative `overhead_tokens`, optional `timeout_seconds`, and a current `verified_price_table` containing model, currency, `valid_until`, `input_minor_per_million` and `output_minor_per_million`. Set `BRAIN_MODEL_API_KEY` through the environment or secret manager, never the JSON file or Git.

The runtime rejects redirects, responses over 2 MB and missing/invalid token usage. It reserves worst-case cost atomically, reconciles actual usage and retains uncertain charges. Any uncertain charge blocks new paid reservations until `resolve_spend.py` is used after independent provider reconciliation. The byte-based input bound must be validated for the chosen tokenizer and all reasoning/billing charges.

## Evidence and output

The runner pins `HEAD`, validates `index.jsonl`, reads six global files plus nine documents per active project, committed session logs and optional allowlisted local snapshots. Reports contain `COMPLETE` or `PARTIAL` source coverage, missing paths, immutable `brain_sha`, provider status and `human_verification: PENDING`.

`COMPLETE` means configured inputs loaded; it is not semantic verification. Model facts must cite evidence from the same project. Recommendations and questions are never approvals. Previous reports are untrusted context.

Use `--now ISO_WITH_OFFSET` only for deterministic synthetic tests. A duplicate successful run fails closed. For an interrupted or failed run, read `docs/recovery.md`; never delete the database to force another attempt.

## Writes and delivery

The runtime never writes Git or sends messages. The separate `writer.py` requires `write_brain=true` and an exact human approval. The separate `transport.py` requires `send_messages=true`, enabled WhatsApp transport, `BRAIN_SEND_ENABLED=true` and exact review approval. Failed or partial reviews are ineligible.

`serve.py` exposes the runtime through an authenticated loopback bridge for n8n. It does not expose writer or transport routes.

## Verification

Offline verification record for the 0.2.0 distribution: `../../docs/test-results.md` and `../../docs/evidence/local-tests-2026-12-22.txt`. Run `python3 -m unittest discover -s global/asistente -p 'test_*.py' -v` for the current suite.
