# Architecture

## 1. System model

Agent-Brain has two distinct persistence layers:

1. **Canonical memory:** a private Git repository containing `index.jsonl`, `brain/<project>/` and portfolio documents. It is the shared, reviewable record.
2. **Execution state:** an owner-only `runtime.sqlite` outside that repository. It contains run attempts, spend reservations, feedback, question links and delivery receipts. It is local to one execution host and is not a substitute for Git or a multi-host lock service.

The public distribution contains only an empty registry, templates, code, protocols and synthetic examples.

## 2. Components

| Component | Responsibility | Side effects |
|---|---|---|
| `bin/brain_registry.py` | Shared registry validation and exact matching | None |
| `bin/brain.py` | Project selection, bounded memory reads and session logs | Local state/log writes only |
| `bin/new-project.py` | Copy template and append a validated registry entry | Local files only |
| `bin/brain-sync.sh` | Fetch, fast-forward, scan and publish committed state | Network only on explicit invocation |
| `global/asistente/runtime.py` | Three review cycles and immutable evidence collection | Local state; optional paid HTTPS call |
| `provider.py` | Simulated adapter and bounded OpenAI-compatible adapter | Paid call only with explicit gates |
| `state_store.py` | Owner-only SQLite initialization and atomic run reservation | Local database |
| `evidence.py` | Strict output shape, project and evidence-reference validation | None |
| `writer.py` | Write an approved evening Markdown file at the same Git SHA | Local file only |
| `serve.py` | Authenticated loopback HTTP bridge for n8n | Sync plus runtime on request |
| `webhook.py` / `feedback.py` | Verify Meta HMAC and queue allowlisted text | Local feedback records |
| `reconcile.py` | Link one message to an existing question | Local link; never approval |
| `transport.py` | Send one explicitly approved template notification | External call only with all gates |
| `update-template.py` | Copy allowlisted public template files | Local update; no delete/commit/push |

## 3. Selection and memory flow

1. Parse every registry entry with the same validator used by runtime and onboarding.
2. Resolve an explicit ID/name/alias or a unique `workspace_keys` entry. Conflicts and ambiguity produce no selection.
3. Save `sessionId`, canonical project ID and selection status in an owner-only file outside the checkout.
4. Read only the selected project's bounded documents. Append start/change/close entries to a date/session log under an atomic lock.
5. Commit logs explicitly. Runtime reads only committed logs from a pinned SHA, so uncommitted drafts cannot silently become shared evidence.

Subagents inherit the parent's project and use separate selection files and worktrees. They never change the parent's selection.

## 4. Review flow

1. Reserve `YYYY-MM-DD-phase` and an attempt number with `BEGIN IMMEDIATE`. A successful review is immutable.
2. Resolve `HEAD` and read the registry, portfolio files, nine project documents and committed logs at that SHA.
3. Optionally import allowlisted local JSON snapshots. No connector performs implicit network discovery.
4. Reject oversized or colliding evidence. Record missing inputs and compute `COMPLETE` or `PARTIAL` source coverage.
5. Select one provider:
   - `null`: source inventory only, no draft.
   - `simulated`: deterministic fixture output, zero cost and no semantic claim.
   - `openai_compatible`: explicit paid call with the controls below.
6. Validate model output strictly. Facts must cite evidence belonging to the same project; questions have stable IDs. Unknown fields and approval claims are rejected.
7. Persist the report and attempt atomically. Human verification remains `PENDING`.

Previous runtime reports are supplied to the model as untrusted, non-authoritative context. `COMPLETE` describes input acquisition, not semantic truth.

## 5. Paid budget lifecycle

- Validate endpoint allowlist, model/currency price match, price expiry, token caps and monthly limit.
- Estimate a conservative input upper bound using bytes plus configured overhead. This must be confirmed for the selected tokenizer and reasoning charges.
- In one write transaction, reject any unresolved uncertain charge, sum current-period spend and reserve the worst-case amount if it fits.
- Require the API key before the request. A missing key removes only the immediate preflight reservation because no request was attempted.
- Reject redirects, cap response bytes and require token usage. Reconcile the reservation to actual usage after a valid response.
- On timeout, malformed output, validation failure or uncertain response, retain the reservation as `uncertain` and block all further paid reservations.
- `resolve_spend.py` changes an uncertain amount only after the operator stops workers and independently reconciles the provider. No automatic refund or retry exists.

## 6. Writer and feedback boundaries

The evening writer requires `write_brain=true`, matching review/approval IDs, a complete reference-checked draft, clean checkout and unchanged `brain_sha`. It writes only `global/DAILY/<date>.md` with exclusive creation. It does not commit, push, update arbitrary project fields or interpret feedback.

WhatsApp transport requires configuration, environment and exact review approval gates. It sends only the review ID through an approved one-parameter template. `accepted` means provider receipt, not destination delivery. Inbound text is HMAC-verified and sender/destination allowlisted; linking it to a question never turns it into approval.

## 7. Concurrency and recovery

SQLite write transactions and a 30-second busy timeout serialize reservations. One date/phase has one active reservation; different phases can execute concurrently. Retries increment the attempt and reservation IDs. A reserved interrupted run must first be abandoned offline with workers stopped.

Git uses a per-common-directory sync lock, clean-checkpoint checks and non-force push. Divergence requires human reconciliation. Parallel agents use separate worktrees; SQLite state must not be shared between machines as a coordination mechanism.

## 8. Update and deployment

The updater copies only code, CI, templates, prompts, n8n assets and documentation. In a Git source it considers tracked files only. It skips artifacts, rejects symlinks and never touches operational memory or deletes removed upstream files. Every update leaves a reviewable diff.

n8n is optional. The preview workflow is disconnected; the bridge workflow invokes the authenticated runtime endpoint. Both ship inactive. Containers require a private network design; loopback is not shared between containers.
