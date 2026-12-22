"""Link inbound feedback to an open question; never interpret it as approval."""
from __future__ import annotations

import argparse
import json
import pathlib
import re

from state_store import open_state

ROOT = pathlib.Path(__file__).resolve().parents[2]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", required=True)
    parser.add_argument("--message", required=True)
    parser.add_argument("--review", required=True)
    parser.add_argument("--question", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-(morning|midday|evening)", args.review):
        parser.error("Invalid review ID")
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,200}", args.question):
        parser.error("Invalid question ID")
    db = open_state(args.state, root=ROOT, create=False)
    try:
        db.execute("BEGIN IMMEDIATE")
        try:
            message = db.execute(
                "SELECT body,status FROM feedback WHERE id=?", (args.message,)
            ).fetchone()
            review = db.execute(
                "SELECT report FROM runs WHERE id=? AND status='finished'", (args.review,)
            ).fetchone()
            if not message or not review or not review[0]:
                raise ValueError("Unknown message or review")
            if message[1] != "pending_review":
                raise ValueError("Message already processed")
            report = json.loads(review[0])
            questions = report.get("draft", {}).get("report", {}).get("questions", [])
            if args.question not in {item.get("question_id") for item in questions}:
                raise ValueError("Question does not belong to this review")
            db.execute(
                "INSERT INTO feedback_links VALUES (?,?,?)",
                (args.message, args.review, args.question),
            )
            db.execute(
                "UPDATE feedback SET status='linked_pending_decision' WHERE id=?", (args.message,)
            )
            db.commit()
        except Exception:
            db.rollback()
            raise
    finally:
        db.close()
    print(
        json.dumps(
            {
                "message_id": args.message,
                "review_id": args.review,
                "question_id": args.question,
                "status": "linked_pending_decision",
                "approved": False,
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
