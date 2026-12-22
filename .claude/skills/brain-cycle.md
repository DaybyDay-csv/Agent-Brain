---
name: brain-cycle
description: Run Agent-Brain daily operating cycle (morning/midday/evening)
---

# Brain Cycle

Run the Agent-Brain daily operating cycle for a specific phase.

## Usage
```
/brain-cycle <morning|midday|evening> [--config <path>] [--state <path>]
```

## Phases
- `morning` - Review yesterday, propose three priorities
- `midday` - Assess progress, adjust recommendations
- `evening` - Consolidate evidence, open questions, feedback for next day

## Requirements
- Private checkout with clean sync
- Config file outside repository (timezone, permissions, model, budget)
- State directory outside repository (SQLite database for reservations, receipts)
- Private repo visibility verified

## Configuration Example
See CLAUDE.md for full config schema. Minimal no-cost config:
```json
{
  "timezone": "Europe/Madrid",
  "permissions": { "paid_calls": false, "write_brain": false, "send_messages": false }
}
```

## Output
JSON report with phase, coverage (PARTIAL), projects, session_evidence.

## Notes
- Coverage remains PARTIAL until external sources verified
- Paid calls require explicit permissions and verified price table
- Each date/phase reserved once; duplicate runs blocked
- Missing sources always marked PARTIAL
