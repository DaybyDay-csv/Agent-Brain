#!/usr/bin/env bash
set -euo pipefail
# Explicitly invoked only; no automatic staging or committing.
root="${BRAIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export BRAIN_ROOT="$root"
printf 'Publication started: %s\n' "$(date -u +%FT%TZ)"
bash "$root/bin/brain-sync.sh" publish
printf 'Publication completed: %s\n' "$(date -u +%FT%TZ)"
