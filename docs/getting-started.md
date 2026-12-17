# Getting started

## 1. Create your private instance

For interactive bootstrap, run `bash bin/setup-private.sh` from the public template checkout. Alternatively use the manual steps below. Do not execute both paths for the same repository.

Install Git, GitHub CLI (gh), Bash, Python 3.11+ and Gitleaks v8. Authenticate gh and Git. Choose a new repository name and replace OWNER and PRIVATE below. Do not use the public repository for operational data.

```bash
git clone https://github.com/DaybyDay-csv/Agent-Brain.git agent-brain-template
gh repo create OWNER/PRIVATE --private --clone
gh repo view OWNER/PRIVATE --json visibility --jq .visibility
```

Continue only if visibility is PRIVATE. From the directory containing both clones:

```bash
git -C agent-brain-template archive HEAD | tar -x -C PRIVATE
cd PRIVATE
git add .
git commit -m "Initialize private Agent-Brain"
git branch -M main
git push -u origin main
```

This copies tracked files without the template Git history. Review the copied files before committing. Enable branch protections and restrict collaborators.

## 2. Register your first project

```bash
cp -R brain/_template brain/demo
printf '%s\n' '{"id":"demo","name":"Demo","path":"brain/demo","status":"active"}' >> index.jsonl
```

Fill in the nine project documents and global/PORTFOLIO.md. Replace the synthetic project name with your own only inside the private instance. Follow docs/project-registry.md. Commit reviewed changes and use bash bin/brain-sync.sh publish.

Alternatively use `python3 bin/new-project.py demo 'Demo project' --confirm-private` instead of the manual registration steps. Run `python3 bin/doctor.py` to check local prerequisites. See [onboarding tools](onboarding-tools.md).

## 3. Connect agents

Give each agent access only to the private instance it needs. Read AGENTS.md and docs/agent-protocol.md. Configure the ChatGPT and ZCode adapters using bin/chatgpt-project-selection.md and bin/zcode-project-selection.md. Verify that the agent announces the correct project, reads its documents and records a session log. Use separate worktrees for parallel changes. See docs/synchronization.md.

## 4. Run a no-cost review

Copy global/asistente/config.example.json outside the checkout. Set timezone and language. Leave paid_calls, write_brain and send_messages disabled. Create a private state directory outside the repository.

```bash
python3 -m unittest discover -s global/asistente -p 'test_*.py' -v
python3 global/asistente/runtime.py morning --config /private/config.json --state /private/state
```

Replace /private paths with actual writable private paths. Run midday and evening similarly. Each date/phase is reserved once. Basic reports are PARTIAL; this is expected.

## 5. Optional automation

Import global/n8n/Brain-Cycles.json inactive. Configure your timezone and inspect the preview. For the bridge variant follow global/n8n/BRIDGE.md; loopback must refer to the bridge host, not an unrelated container. Enable schedules only after testing. Provider and WhatsApp setup require your own credentials and explicit permissions; see global/asistente/RUNTIME.md, HARDENING.md, WHATSAPP.md and WEBHOOK.md. Do not expose the runtime bridge publicly.

## 6. Acceptance

Confirm private visibility, clean synchronization, correct project selection, session logging, successful synthetic tests and three no-cost reviews. Live provider, n8n and WhatsApp validation are separate deployment checks. Do not enable spending or messaging until those checks pass.
