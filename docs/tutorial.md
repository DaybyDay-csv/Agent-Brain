# Tutorial: from a new project to a two-agent hand-off

This walkthrough creates a throwaway private-like instance in `/tmp` using only synthetic data.
It takes about two minutes and makes no external calls.

## 1. Prepare an instance

```bash
git clone https://github.com/DaybyDay-csv/Agent-Brain.git /tmp/agent-brain-tutorial
cd /tmp/agent-brain-tutorial
python3 bin/doctor.py
```

`doctor.py` checks Git, Bash, Python 3.11+, the registry and the template. It does not check
remote visibility; when you use a real private repository verify it with
`gh repo view OWNER/REPO --json visibility`.

## 2. Register a project

```bash
python3 bin/new-project.py website 'Synthetic Website' \
  --alias web --workspace-key website-ws --activate --confirm-private
```

This creates `brain/website/` from the template and appends an active registry entry. Fill its
nine documents with real content only in a private instance; here use synthetic text:

```bash
cat > brain/website/decisions.md <<'MEM'
DEC-001: Use a static site generator. Status: approved in this tutorial. Rationale: cheap hosting.
MEM
```

## 3. First agent session

State files stay outside the checkout with mode 700:

```bash
install -d -m 700 /tmp/agent-brain-tutorial-state
python3 bin/brain.py select web --session agent-a \
  --state /tmp/agent-brain-tutorial-state/a.json
python3 bin/brain.py read --state /tmp/agent-brain-tutorial-state/a.json
python3 bin/brain.py log --state /tmp/agent-brain-tutorial-state/a.json \
  --phase start --result 'Draft the homepage' --evidence 'brain/website/OBJECTIVES.md' \
  --timezone Etc/UTC
```

The `read` output includes the project registry entry, every project document and recent
session logs.

## 4. Commit and hand off

```bash
git add brain/website index.jsonl global/PORTFOLIO.md
git -c user.name='Synthetic' -c user.email='synthetic@example.invalid' commit -m 'Add website project'
```

A second agent can now select by workspace key and recover the decision without any chat history:

```bash
python3 bin/brain.py select --workspace-key website-ws --session agent-b \
  --state /tmp/agent-brain-tutorial-state/b.json
python3 bin/brain.py read --state /tmp/agent-brain-tutorial-state/b.json | grep -F 'DEC-001'
python3 bin/brain.py log --state /tmp/agent-brain-tutorial-state/b.json \
  --phase start --result 'Continue from recovered context' --evidence 'DEC-001' --timezone Etc/UTC
```

Agent A and agent B write separate log files (`log/YYYY-MM-DD-agent-a.md` and `...-agent-b.md`),
so neither overwrites the other.

## 5. Run a review cycle with the simulated provider

Copy the config outside the checkout and run the three phases with a fixed UTC time:

```bash
cp global/asistente/config.simulated.json /tmp/agent-brain-tutorial-state/config.json
for phase in morning midday evening; do
  python3 global/asistente/runtime.py "$phase" \
    --config /tmp/agent-brain-tutorial-state/config.json \
    --state /tmp/agent-brain-tutorial-state/runtime \
    --now 2026-01-01T22:00:00+00:00
done
```

Each report has `coverage: COMPLETE` for configured inputs and status
`simulated_human_review_required`. Running the same phase again fails closed (duplicate
prevention); the simulated provider makes no network call and costs nothing.

## 6. Clean up

```bash
rm -rf /tmp/agent-brain-tutorial /tmp/agent-brain-tutorial-state
```

For the full automated version (including human-approved evening writing and template update),
run `python3 examples/run-synthetic.py --target /tmp/agent-brain-demo` and read `docs/demo.md`.
