#!/usr/bin/env bash
# Interactive bootstrap; requires authenticated gh and Git.
set -euo pipefail
for cmd in git gh tar; do command -v "$cmd" >/dev/null || { echo "Missing $cmd" >&2; exit 1; }; done
read -r -p "New private repository (OWNER/NAME): " repo
[[ "$repo" =~ ^[A-Za-z0-9-]+/[A-Za-z0-9_.-]+$ ]] || exit 1
[[ "$repo" != "DaybyDay-csv/Agent-Brain" ]] || exit 1
name="${repo##*/}"
[[ "$name" != "." && "$name" != ".." && ! -e "$name" ]] || exit 1
read -r -p "Create $repo as a NEW private repository? Type yes: " answer
[[ "$answer" == yes ]] || exit 1
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# Archive only the published public template, never the caller's operational checkout.
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
git clone --depth 1 https://github.com/DaybyDay-csv/Agent-Brain.git "$tmp/template"
gh repo create "$repo" --private --clone
[[ "$(gh repo view "$repo" --json visibility --jq .visibility)" == PRIVATE ]] || { echo "Privacy check failed" >&2; exit 1; }
git -C "$tmp/template" archive HEAD | tar -x -C "$name"
source_sha="$(git -C "$tmp/template" rev-parse HEAD)"
printf '%s\n' "$source_sha" > "$name/TEMPLATE_SOURCE"
echo "Private repository created from template revision $source_sha."
echo "Review files in $name, then commit and push explicitly."
echo "Read docs/getting-started.md and run python3 bin/doctor.py."
