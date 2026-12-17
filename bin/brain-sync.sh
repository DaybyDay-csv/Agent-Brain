#!/usr/bin/env bash
set -euo pipefail
export GIT_TERMINAL_PROMPT=0
cd "${BRAIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
cd "$(git rev-parse --show-toplevel)"
branch="${BRAIN_BRANCH:-main}"
remote="${BRAIN_REMOTE:-origin}"
fail(){ printf '%s\n' "$*" >&2; exit 1; }
[[ "$(git branch --show-current)" == "$branch" ]] || fail "Use canonical checkout on $branch."
mode="${1:-pull}"
case "$mode" in pull|publish|status) ;; *) fail "Usage: brain-sync.sh pull|publish|status";; esac
lock="$(git rev-parse --git-common-dir)/agent-brain-sync.lock"
mkdir "$lock" 2>/dev/null || fail "Sync locked; verify no active process before removing $lock."
trap 'rmdir "$lock"' EXIT
for op in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply; do
 [[ ! -e "$(git rev-parse --git-path "$op")" ]] || fail "Finish pending Git operation first."
done
git fetch --no-tags "$remote" "refs/heads/$branch:refs/remotes/$remote/$branch"
ref="refs/remotes/$remote/$branch"
if [[ "$mode" == status ]]; then
 git status --short
 git rev-list --left-right --count "$ref...HEAD"
 git rev-parse "$ref"
 exit 0
fi
[[ -z "$(git status --porcelain --untracked-files=all)" ]] || fail "Uncommitted changes; preserve and review before syncing."
if [[ "$mode" == pull ]]; then
 if git merge-base --is-ancestor "$ref" HEAD; then
  printf '%s\n' "Remote incorporated; local commits may remain unpublished."
 else
  git merge --ff-only "$ref"
 fi
 exit 0
fi
if ! git merge-base --is-ancestor "$ref" HEAD; then
 if git merge-base --is-ancestor HEAD "$ref"; then git merge --ff-only "$ref"; exit 0; fi
 fail "Diverged history. Reconcile manually, review and retry."
fi
[[ "$(git rev-parse HEAD)" != "$(git rev-parse "$ref")" ]] || exit 0
# Fail closed: only a verified private GitHub destination may receive operational memory.
command -v gh >/dev/null || fail "Install and authenticate gh to verify repository privacy."
url="$(git remote get-url --push "$remote")"
case "$url" in
 https://github.com/*) slug="${url#https://github.com/}" ;;
 git@github.com:*) slug="${url#git@github.com:}" ;;
 *) fail "Unsupported push remote; cannot verify privacy." ;;
esac
slug="${slug%.git}"
[[ "$slug" =~ ^[A-Za-z0-9-]+/[A-Za-z0-9_.-]+$ ]] || fail "Invalid GitHub repository."
[[ "$(git remote get-url --push --all "$remote" | wc -l | tr -d ' ')" == 1 ]] || fail "Multiple push destinations forbidden."
[[ "$(gh repo view "$slug" --json visibility --jq .visibility)" == PRIVATE ]] || fail "Push destination is not verified private."
command -v gitleaks >/dev/null || fail "Install gitleaks before publishing."
gitleaks git --redact --log-opts="$ref..HEAD" .
gitleaks dir --redact .
printf '%s\n' "Secret scanning is not a privacy audit. Publish only reviewed commits."
git push "$remote" "HEAD:refs/heads/$branch"
actual="$(git ls-remote --exit-code "$remote" "refs/heads/$branch" | cut -f1)"
[[ "$actual" == "$(git rev-parse HEAD)" ]] || fail "Remote advanced or verification failed; inspect before retry."
printf 'Verified remote revision: %s\n' "$actual"
