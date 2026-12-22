# Getting started

## 1. Evaluate without accounts or spending

Install Python 3.11+, Git and Bash. From the public checkout:

```bash
python3 examples/run-synthetic.py --target /tmp/agent-brain-demo
python3 -m unittest discover -s global/asistente -p 'test_*.py' -v
python3 bin/test_onboarding.py -v
python3 bin/test_sync.py -v
python3 bin/test_update.py -v
python3 bin/test_distribution.py -v
```

The example uses a new target and creates a sibling `-state` directory. It performs no network or paid call and does not publish. Do not reuse an existing target.

## 2. Create a private operational repository

### Interactive GitHub path

Install Git, Bash, Python 3.11+, GitHub CLI and Gitleaks v8. Authenticate `gh`. From the public template checkout:

```bash
bash bin/setup-private.sh
```

Enter a new `OWNER/REPOSITORY` and type `yes`. The script clones the public template, creates a private repository and checks `visibility == PRIVATE`. It does not commit or push the imported files for you. Live creation requires the owner's GitHub authorization and is not part of offline tests.

### Manual path

```bash
git clone https://github.com/DaybyDay-csv/Agent-Brain.git agent-brain-template
gh repo create OWNER/PRIVATE --private --clone
gh repo view OWNER/PRIVATE --json visibility --jq .visibility
```

Continue only when the result is `PRIVATE`. From the directory containing both clones:

```bash
git -C agent-brain-template archive HEAD | tar -x -C PRIVATE
git -C agent-brain-template rev-parse HEAD > PRIVATE/TEMPLATE_SOURCE
cd PRIVATE
git add .
git commit -m "Initialize private Agent-Brain"
git branch -M main
git push -u origin main
```

This imports tracked files without template history. Review every file before committing. Restrict collaborators and protect the canonical branch. Never run both bootstrap paths for the same target.

## 3. Register the first project

```bash
python3 bin/doctor.py
python3 bin/new-project.py demo 'Demo project' \
  --alias demo --workspace-key demo-workspace --activate --confirm-private
```

`--confirm-private` is an operator assertion, not a replacement for the visibility check. Without `--activate`, the project is created as `proposed` and runtime ignores it until you explicitly change its status. The registry is appended atomically; the script never commits or pushes.

Fill the nine documents under `brain/demo/` and update `global/PORTFOLIO.md`. Keep commitments awaiting human approval distinct from confirmed decisions. Then:

```bash
git add brain/demo index.jsonl global/PORTFOLIO.md
git commit -m 'Register demo project'
bash bin/brain-sync.sh publish
```

`publish` requires authenticated `gh`, Gitleaks, a single supported GitHub push destination and verified private visibility. Review the diff yourself: secret scanners cannot recognize every private fact.

## 4. Connect agents

Follow [agent configuration](agent-configuration.md). Select a project by exact ID/alias or workspace key, read its memory and record a session log. Use separate state files and worktrees for parallel agents.

## 5. Run reviews without spending

Copy `global/asistente/config.example.json` to an owner-only location outside the checkout. Set the IANA timezone. Leave all permissions and transport disabled.

```bash
bash bin/brain-sync.sh pull
python3 global/asistente/runtime.py morning --config /private/config.json --state /private/runtime
python3 global/asistente/runtime.py midday --config /private/config.json --state /private/runtime
python3 global/asistente/runtime.py evening --config /private/config.json --state /private/runtime
```

A `null` provider produces a source inventory without an AI draft. To exercise the complete writer flow without AI, use `config.simulated.json` instead. Simulated output is explicitly marked and has no semantic value.

Each local date/phase is reserved once. Do not delete the database to bypass a duplicate. Follow [recovery](recovery.md) if a run was interrupted.

## 6. Approve an evening review

Inspect the evidence and draft, then write the final Markdown yourself. Enable `permissions.write_brain` only for the approved environment. The checkout must be clean and still at the reviewed SHA.

```bash
python3 global/asistente/writer.py \
  --state /private/runtime --config /private/config.json \
  --review 2026-01-01-evening --approve 2026-01-01-evening \
  --markdown /private/approved-evening.md
```

The writer creates `global/DAILY/2026-01-01.md` only. Review, commit and publish explicitly. It does not update arbitrary project fields, infer approval or send a message.

## 7. Optional integrations and activation

- [Runtime and provider setup](../global/asistente/RUNTIME.md)
- [n8n](../global/n8n/README.md) and [bridge](../global/n8n/BRIDGE.md)
- [WhatsApp](../global/asistente/WHATSAPP.md) and [webhook](../global/asistente/WEBHOOK.md)
- [Template updates](synchronization.md#template-updates)
- [Production checklist](production-checklist.md)

Keep every workflow inactive until synthetic acceptance, live test-environment checks and a seven-day shadow comparison are complete. Enable paid calls, writing and messaging independently.
