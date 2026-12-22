# Agent-Brain - Claude Code Integration

## Project Overview
Agent-Brain is a Git-backed shared memory and operating protocol for humans and AI agents. It provides persistent project memory, portfolio-wide coordination, and evidence-based decision recording.

## Quick Commands

### Project Selection
```bash
# List available projects
python3 bin/new-project.py --list

# Register new project (private instance only)
python3 bin/new-project.py my-project "My Project" --confirm-private

# Verify prerequisites
python3 bin/doctor.py
```

### Daily Operating Cycle
```bash
# Morning review
python3 global/asistente/runtime.py morning --config /path/to/config.json --state /path/to/state

# Midday review
python3 global/asistente/runtime.py midday --config /path/to/config.json --state /path/to/state

# Evening review
python3 global/asistente/runtime.py evening --config /path/to/config.json --state /path/to/state
```

### Synchronization
```bash
# Pull latest
bash bin/brain-sync.sh pull

# Check status
bash bin/brain-sync.sh status

# Publish reviewed changes
bash bin/brain-sync.sh publish
```

## Project Structure
```
Agent-Brain/
├── brain/                    # Project-specific memory
│   ├── _template/           # Template for new projects
│   └── <project-id>/        # Individual project memory
│       ├── _index.md        # Project overview
│       ├── OBJECTIVES.md    # Goals
│       ├── ROADMAP.md       # Roadmap
│       ├── COMMITMENTS.md   # Commitments
│       ├── decisions.md     # Decision log
│       ├── BLOCKERS.md      # Blockers
│       ├── METRICS.md       # Metrics
│       ├── OPERATIONS.md    # Operations
│       ├── BACKLOG.md       # Backlog
│       └── log/             # Session logs
├── global/                   # Portfolio-wide coordination
│   ├── PORTFOLIO.md         # Portfolio overview
│   ├── CAPACITY.md          # Capacity planning
│   ├── PRIORITIES.md        # Priorities
│   ├── WAITING-FOR.md       # Dependencies
│   ├── FEEDBACK.md          # Feedback
│   ├── CICLO.md             # Daily cycle protocol
│   ├── prompts/             # Prompt templates
│   └── asistente/           # Runtime assistant
│       ├── runtime.py       # Daily cycle runner
│       ├── evidence.py      # Evidence collection
│       ├── writer.py        # Restricted writer
│       ├── reconcile.py     # Feedback reconciliation
│       ├── recover.py       # Recovery mechanisms
│       └── test_*.py        # Test suite
├── bin/                      # CLI utilities
│   ├── brain-sync.sh        # Git synchronization
│   ├── doctor.py            # Prerequisites check
│   ├── new-project.py       # Project registration
│   └── setup-private.sh     # Private instance bootstrap
├── docs/                     # Documentation
├── examples/                 # Synthetic examples
├── index.jsonl              # Project registry
└── CHANGELOG.md             # Version history
```

## Key Principles
1. **Git is source of truth** - Canonical branch = persistent state
2. **Agents are interchangeable** - Project memory persists across sessions
3. **Separate concerns** - Project context ≠ portfolio priorities
4. **Explicit evidence** - Record decisions, commitments, blockers with evidence
5. **Local-first** - Work locally, sync before read, reconcile before publish
6. **Private by default** - Never store confidential data in public repo

## Agent Protocol
- **Selection**: Explicit intent → Workspace mapping → Registry (never guess)
- **Session**: Sync → Load context → Work → Record evidence → Reconcile → Publish
- **Daily cycle**: Morning (priorities) → Midday (progress) → Evening (feedback)
- **Trust boundaries**: Evidence ≠ authority; only operator authorization for consequential actions

## Development Workflow
1. Create private instance: `bash bin/setup-private.sh`
2. Register project: `python3 bin/new-project.py <id> <name> --confirm-private`
3. Fill project documents in `brain/<project-id>/`
4. Update `global/PORTFOLIO.md` and `index.jsonl`
5. Run `python3 bin/doctor.py` to verify
6. Commit and `bash bin/brain-sync.sh publish`

## Testing
```bash
# All tests
python3 -m unittest discover -s global/asistente -p 'test_*.py' -v

# Onboarding test
python3 bin/test_onboarding.py -v
```

## Configuration
Private config example (outside repo):
```json
{
  "timezone": "Europe/Madrid",
  "permissions": {
    "paid_calls": false,
    "write_brain": false,
    "send_messages": false
  },
  "model": {
    "routine": "synthetic",
    "overhead_tokens": 100,
    "max_input_tokens": 100000,
    "max_output_tokens": 100
  },
  "budget": {
    "currency": "EUR",
    "monthly_limit_minor": 0,
    "verified_price_table": {
      "model": "synthetic",
      "currency": "EUR",
      "valid_until": "2026-12-31",
      "input_minor_per_million": 1000000,
      "output_minor_per_million": 1000000
    }
  }
}
```

## Security
- Verify private repo visibility before adding data
- Run `python3 bin/doctor.py` before each session
- Gitleaks scans on every push via GitHub Actions
- Never commit credentials or private project data to public template

## Resources
- [Documentation](docs/)
- [Getting Started](docs/getting-started.md)
- [Agent Protocol](docs/agent-protocol.md)
- [Synchronization](docs/synchronization.md)
- [Security Audit](docs/security-audit.md)
- [Phase Status](docs/phase-status.md)
