#!/usr/bin/env bash
set -euo pipefail
[[ "$(uname -s)" == Darwin ]] || { echo "macOS required" >&2; exit 1; }
root="${BRAIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export BRAIN_ROOT="$root"
bash "$root/bin/brain-sync.sh" pull
plist="$(python3 - "$root" <<'PY'
import os, pathlib, plistlib, sys
root = pathlib.Path(sys.argv[1]).resolve()
home = pathlib.Path.home()
logs = home / "Library/Logs/agent-brain"
agents = home / "Library/LaunchAgents"
logs.mkdir(parents=True, exist_ok=True)
agents.mkdir(parents=True, exist_ok=True)
path = agents / "com.agent-brain.pull.plist"
interval = int(os.environ.get("BRAIN_PULL_INTERVAL", "120"))
if interval < 30: raise SystemExit("Minimum interval: 30 seconds")
with path.open("wb") as f:
    plistlib.dump({"Label":"com.agent-brain.pull","ProgramArguments":["/bin/bash",str(root/"bin/brain-sync.sh"),"pull"],"EnvironmentVariables":{"BRAIN_ROOT":str(root),"BRAIN_BRANCH":os.environ.get("BRAIN_BRANCH","main"),"BRAIN_REMOTE":os.environ.get("BRAIN_REMOTE","origin")},"RunAtLoad":True,"StartInterval":interval,"StandardOutPath":str(logs/"pull.log"),"StandardErrorPath":str(logs/"pull-error.log")},f)
print(path)
PY
)"
plutil -lint "$plist"
domain="gui/$(id -u)"
if launchctl print "$domain/com.agent-brain.pull" >/dev/null 2>&1; then launchctl bootout "$domain/com.agent-brain.pull"; fi
launchctl bootstrap "$domain" "$plist"
launchctl print "$domain/com.agent-brain.pull" >/dev/null
echo "Installed pull-only service. No automatic publication."
