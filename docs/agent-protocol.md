# Shared agent protocol

Configure a private operational repository, canonical branch (default main), IANA time zone, project registry and optional workspace mappings. Never use the public distribution for real records.

## Selection order
1. Explicit destination: resolve exact canonical ID or verified alias, even if the workspace differs.
2. Active workspace or chat project: use only a unique registered mapping; resolve local symlinks before comparing paths.
3. Unambiguous task context: use a unique verified project indicated by the task and files. Casual mentions, generic directories and previous unrelated chats are insufficient.
4. Multiple plausible destinations: announce `Brain: project to confirm` and name candidates. No evidence: announce `Brain: no project assigned`. Continue safe unassigned work without writing project records.

Verify the project index exists. Exclude internal templates and legacy folders. Select subprojects only when explicitly identified and registered. For cross-project reviews use global scope without changing the active project. Announce `Brain: <canonical project>` in the first visible response and proceed; correct selection before further writes if the user corrects it.

## Session lifecycle
- Read canonical branch or synchronize local checkout. If unavailable, state the last known revision and limitations.
- Load index and relevant project files, global portfolio and priorities as needed. Subagents inherit the parent scope and use separate worktrees or branches; they must not change shared selection.
- For write tasks, record start, meaningful changes and close with stable task/session ID, timestamp and zone, phase, evidence, remaining work, owner and known deadline. Read-only questions do not write. Use separate session logs to avoid collisions.
- Work on implementation in the project's own repository; Brain stores context and decisions, not arbitrary source snapshots. Record confirmed decisions only in the accepted decision history.
- Review changes for secrets and private information. Reconcile concurrent changes, preserving both contributions. Publish using expected head SHA and non-force update; if head moves, re-read and integrate before retry. Verify canonical state. If publishing fails, retain pending local changes where possible and report the failure.

## Global reviews
Morning, midday and evening requests are global and do not alter project selection. Follow global/CICLO.md. Manual review does not schedule or deliver messages automatically. Simulations do not write. Reconcile existing reviews by stable ID; associate feedback with the exact review and question. Never invent user answers.
