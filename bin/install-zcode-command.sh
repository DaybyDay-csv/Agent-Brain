#!/usr/bin/env bash
set -euo pipefail
root="${BRAIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
target="${1:-$HOME/.zcode/commands/brain.md}"
python3 - "$root" "$target" <<'PY'
from pathlib import Path
import sys
root, target = map(Path, sys.argv[1:])
root = root.resolve()
target = target.expanduser()
target.parent.mkdir(parents=True, exist_ok=True)
if target.exists():
    raise SystemExit(f"Refusing to overwrite existing command: {target}. Merge instructions manually.")
target.write_text(f"""# Brain command
Read {root / 'AGENTS.md'} and {root / 'bin/zcode-project-selection.md'}.
Use the private operational checkout at {root}.
- sync: run bash bin/brain-sync.sh pull from that checkout.
- status: run bash bin/brain-sync.sh status.
- publish: review committed changes and run bash bin/brain-sync.sh publish only with authorization.
- open <id>: verify registry and select for this session.
- morning / midday / evening: follow global/CICLO.md; manual reviews do not send or schedule.
- no argument: show selected project or ask only if ambiguous.
Report actual results; never invent successful execution.
""", encoding="utf-8")
print(target)
PY
