# Acceptance and rollback

Run the 59 offline tests with:

```bash
python3 -m unittest discover -s global/asistente -p 'test_*.py' -v
python3 bin/test_onboarding.py -v
python3 bin/test_sync.py -v
python3 bin/test_update.py -v
python3 bin/test_distribution.py -v
```

The fixtures cover a synthetic two-project portfolio, missing sources, duplicate and concurrent runs, concurrent budget reservation, model failure, invented/cross-project evidence, interrupted-run recovery, provider-spend reconciliation, unauthorized feedback, exact question linkage, uncertain delivery and concurrent-safe session logs. Local Git fixtures exercise publication and update preservation. A real loopback HTTP test covers the n8n bridge; n8n itself and Meta/provider APIs are not live-tested.

Run `examples/run-synthetic.py --target /tmp/agent-brain-demo` for the complete owner journey. See `docs/test-results.md` for the real/simulated/pending distinction and `docs/recovery.md` for rollback.

Production still requires live test-environment evidence, a seven-day shadow comparison with no messages or canonical writes, discrepancy review and explicit staged-cutover approval. Never claim a test passed without dated evidence.
