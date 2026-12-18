# Evidence and approved writing

`source_reader.collect(root, sha, entries)` reads committed session logs at a pinned revision and returns project-scoped evidence. Filename dates are hints, not verified event timestamps. Runtime also adds pinned project documents and optional external snapshots to the catalog before calling `evidence.validate`.

Reference checks do not prove semantic truth. After reviewing an eligible complete evening report, write the final Markdown and run:

```bash
python3 global/asistente/writer.py \
  --state /private/state --config /private/config.json \
  --review 2026-01-01-evening --approve 2026-01-01-evening \
  --markdown /private/approved.md
```

The command requires `write_brain=true`, a clean checkout and the same `brain_sha`. It creates only `global/DAILY/2026-01-01.md`, refuses existing files and never stages, commits or pushes. Review privacy and diff before committing and using `brain-sync.sh publish`.

Updating existing reviews, arbitrary project records and semantic conflict reconciliation remain manual. Command-line approval is not an identity authentication mechanism; restrict local access. Do not expose the writer through the HTTP bridge.
