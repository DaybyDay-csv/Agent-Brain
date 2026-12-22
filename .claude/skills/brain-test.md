---
name: brain-test
description: Run Agent-Brain test suite
---

# Brain Test

Run the Agent-Brain synthetic test suite.

## Usage
```
/brain-test [suite]
```

## Suites
- `assistant` - All assistant tests (default): evidence, feedback, runtime, reconcile, recovery, writer
- `onboarding` - Onboarding tools test (new-project.py, doctor.py)
- `all` - Both suites

## Behavior
- Runs tests in isolated temporary directories
- Uses synthetic fixtures only
- No external dependencies or network calls
- Validates: registry, project creation, daily cycles, evidence validation, feedback reconciliation, recovery, writer guards

## Requirements
- Python 3.11+
- Git available
- Clean checkout recommended

## Output
Test results with pass/fail status. All 13 tests should pass in synthetic mode.
