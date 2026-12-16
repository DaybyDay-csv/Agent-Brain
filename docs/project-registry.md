# Project registry

`index.jsonl` is UTF-8 JSON Lines, one object per project. Required fields: `id` (unique stable slug), `name`, `path` (relative directory containing _index.md), `status` (proposed/active/paused/archived). Optional: `aliases` (array), `workspace_keys` (array of non-sensitive logical identifiers), `parent_id` (registered parent).

Synthetic example:

```json
{"id":"demo","name":"Demo Project","path":"brain/demo","status":"active","aliases":["demo project"],"workspace_keys":["demo-workspace"]}
```

Keep machine-specific absolute paths in ignored local configuration. Reject duplicate IDs, ambiguous aliases and paths escaping brain/. Do not register `_template` or internal folders. Update registry and portfolio together when adding or archiving a project. No real project entries belong in the public distribution.
