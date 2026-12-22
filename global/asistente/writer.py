"""Write an explicitly approved evening review locally. Never commit or push."""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess

from state_store import open_state

ROOT = pathlib.Path(__file__).resolve().parents[2]
ELIGIBLE_STATUSES = {"simulated_human_review_required", "reference_checked_human_review_required"}


def git(*args: str) -> str:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--review", required=True)
    parser.add_argument("--approve", required=True)
    parser.add_argument("--markdown", required=True, help="Human-reviewed Markdown file")
    args = parser.parse_args()
    review_id = args.review
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-evening", review_id) or args.approve != review_id:
        parser.error("Explicit evening approval required")
    config = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    if config.get("permissions", {}).get("write_brain") is not True:
        parser.error("Brain writing disabled by configuration")
    if git("status", "--porcelain"):
        parser.error("Clean checkout required")
    db = open_state(args.state, root=ROOT, create=False)
    try:
        row = db.execute("SELECT report FROM runs WHERE id=? AND status='finished'", (review_id,)).fetchone()
    finally:
        db.close()
    if not row or not row[0]:
        parser.error("Unknown or unfinished review")
    report = json.loads(row[0])
    if report.get("status") not in ELIGIBLE_STATUSES or report.get("coverage") != "COMPLETE":
        parser.error("Only complete, reference-checked reviews are eligible")
    if report.get("human_verification") != "PENDING" or "draft" not in report:
        parser.error("Review is not pending human verification")
    if git("rev-parse", "HEAD") != report.get("brain_sha"):
        parser.error("Revision changed; regenerate and re-review the proposal")
    markdown = pathlib.Path(args.markdown).expanduser()
    if markdown.stat().st_size > 1_000_000:
        parser.error("Approved review too large")
    body = markdown.read_text(encoding="utf-8")
    if not body.strip():
        parser.error("Empty review")
    destination = ROOT / "global/DAILY" / f"{review_id[:10]}.md"
    if destination.parent.resolve() != ROOT / "global/DAILY":
        parser.error("Unsafe destination")
    with destination.open("x", encoding="utf-8") as output:
        output.write(body.rstrip() + "\n")
    print("Draft created:", destination.relative_to(ROOT))
    print("Review privacy and diff, commit explicitly, then use brain-sync.sh publish.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
