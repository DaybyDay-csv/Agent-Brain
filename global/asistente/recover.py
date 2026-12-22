"""Offline recovery for interrupted runs. Stop every worker before use."""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sqlite3

from state_store import open_state

ROOT = pathlib.Path(__file__).resolve().parents[2]


def abandon(db: sqlite3.Connection, review_id: str) -> None:
    db.execute("BEGIN IMMEDIATE")
    try:
        row = db.execute("SELECT status FROM runs WHERE id=?", (review_id,)).fetchone()
        if row != ("reserved",):
            raise ValueError("Only reserved runs can be abandoned")
        report = {
            "review_id": review_id,
            "status": "abandoned",
            "coverage": "PARTIAL",
            "missing": ["interrupted execution"],
            "sources": [],
            "session_evidence": [],
            "projects": [],
            "provider": None,
            "human_verification": "PENDING",
        }
        db.execute("UPDATE runs SET status='abandoned',report=? WHERE id=?", (json.dumps(report), review_id))
        db.execute(
            "UPDATE run_attempts SET status='abandoned',error='operator_abandoned' "
            "WHERE review_id=? AND status='reserved'",
            (review_id,),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", required=True)
    parser.add_argument("--review", required=True)
    parser.add_argument("--confirm-workers-stopped", action="store_true")
    args = parser.parse_args()
    if not args.confirm_workers_stopped:
        parser.error("Stop all workers first")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-(morning|midday|evening)", args.review):
        parser.error("Invalid review")
    db = open_state(args.state, root=ROOT, create=False)
    try:
        abandon(db, args.review)
    finally:
        db.close()
    print("Abandoned; spend retained; retry explicitly with runtime.py --retry after inspection")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
