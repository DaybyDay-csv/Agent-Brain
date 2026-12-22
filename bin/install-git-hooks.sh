#!/usr/bin/env bash
# Enable the tracked Git hooks in this checkout (local only, no network).
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
git -C "$root" config core.hooksPath .githooks
chmod +x "$root"/.githooks/pre-commit "$root"/.githooks/post-merge
echo "Git hooks enabled: core.hooksPath=.githooks"
