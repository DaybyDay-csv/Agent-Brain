# Benchmarks

Reproducible offline comparison of **Agent-Brain** against an equivalent manual
`grep`/`cat` workflow that has the same synthetic project documents but no registry,
selection CLI, persistent session state or cycle guard.

No network, paid API or real data is used. Every run builds a fresh synthetic instance,
so results are independent of this repository's history.

## Reproduce

```bash
python3 benchmarks/benchmark.py --repetitions 5 \
  --output benchmarks/results/2026-12-22.json
```

Raw results: [`results/2026-12-22.json`](results/2026-12-22.json) (5 repetitions,
2026-12-22, macOS, Python 3.14.6, Git 2.50.1). The runner prints the same JSON it writes.

## Fixture

- Synthetic private instance with 5 active projects (`bench-1` … `bench-5`), each with the nine
  brain documents, a synthetic `DEC-<n>-001` decision and a `log/` directory.
- Target task: recover project `bench-3` ("Benchmark Project 3"), find `DEC-3-001`, record a
  two-session log, resume after interruption, and detect a duplicate morning cycle.
- The "without Agent-Brain" path scans `brain/*/_index.md` for the project name, then reads the
  matching project's documents directly; logs are appended to a single Markdown file; the duplicate
  cycle is a plain command with no guard.
- The "with Agent-Brain" path uses `bin/brain.py select`, `bin/brain.py read`,
  `bin/brain.py log` and `global/asistente/runtime.py` with the simulated provider.

## Metrics

| Metric | How it is measured |
|---|---|
| Context bytes | UTF-8 bytes returned/read to recover the project context and decision |
| Estimated tokens | `bytes / 4` (explicit heuristic, **not** a tokenizer count) |
| Retrieval time | `time.perf_counter()` around the recovery command(s), median of 5 runs |
| Task success | Deterministic assertion (correct project, decision present, logs present) |
| Duplicate cycle guard | First runtime cycle exits 0 and an identical second cycle exits non-zero |
| Cost | `estimated tokens / 1,000,000 × 3.0 USD`; the price is an explicit assumption for illustration |

## Results (5 repetitions, medians)

| Scenario | Agent-Brain | Manual workflow | Difference |
|---|---:|---:|---|
| Project recovery + decision: bytes loaded | 895 | 1,162 | 267 fewer bytes (23.0% less in this fixture) |
| Project recovery + decision: estimated tokens (bytes/4) | 224 | 290 | 66 fewer estimated tokens |
| Project recovery + decision: wall time | 0.62 s | 0.004 s | CLI subprocess startup makes Agent-Brain slower on a tiny fixture |
| Project recovery + decision: success rate | 5/5 | 5/5 | Equal |
| Session resume after interruption: bytes | 895 | 1,162 | 267 fewer bytes (re-selects vs. recovered state) |
| Session resume after interruption: wall time | 0.27 s | 0.003 s | Slower due to Python startup |
| Session resume: success rate | 5/5 | 5/5 | Equal |
| Session logging: success | 5/5 (two per-session files) | 5/5 (one shared file) | Equal functional result; Agent-Brain isolates sessions |
| Session logging: wall time | 1.47 s | 0.0014 s | Slower due to six CLI calls |
| Duplicate cycle blocked | 5/5 | 0/5 | Manual path re-ran the command twice in every repetition |
| Estimated cost per recovery at assumed 3 USD/1M tokens | 0.000672 USD | 0.000870 USD | ~0.000198 USD at the assumed price |

The 23.0% byte reduction is specific to this small fixture and the baseline's efficient
index-scan strategy. It is **not** a general claim about LLM token savings: real token counts
depend on the model tokenizer, system prompt, conversation history and how much surrounding
context an agent loads. In this fixture the dominant difference is structural (persisted
selection, per-session log files and a duplicate-cycle guard), not raw size.

## Limitations

- No large language model is executed, so "tokens" are a `bytes / 4` estimate and cost is
  hypothetical. The harness is deterministic and free to run.
- The fixture documents are intentionally small; the manual workflow is already efficient
  (it reads only matched project documents), which keeps the measured byte difference modest.
- Latency includes Python interpreter startup for each Agent-Brain CLI call; on large
  repositories the baseline's scan cost would grow while Agent-Brain's does not.
- Agent behavior (continuity errors, duplicated work, decision traceability) is not measured with
  a model in the loop. The benchmark measures the deterministic primitives those properties
  depend on: persisted state, per-session logs and the duplicate-run guard.
- Results are from a single machine/OS; absolute times vary by host. Re-run the command above
  to reproduce and compare.
