"""Resolve an uncertain provider charge after independent provider reconciliation."""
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
    parser.add_argument("--reservation", required=True)
    parser.add_argument("--actual-minor", required=True, type=int)
    parser.add_argument("--confirm-workers-stopped", action="store_true")
    parser.add_argument("--confirm-provider-reconciled", action="store_true")
    args = parser.parse_args()
    if not args.confirm_workers_stopped or not args.confirm_provider_reconciled:
        parser.error("Stop workers and independently reconcile the provider charge first")
    if not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}-(morning|midday|evening)(#[2-9][0-9]*)?", args.reservation
    ):
        parser.error("Invalid reservation ID")
    if not 0 <= args.actual_minor <= 2**63 - 1:
        parser.error("Invalid actual charge")
    db = open_state(args.state, root=ROOT, create=False)
    try:
        db.execute("BEGIN IMMEDIATE")
        try:
            row = db.execute(
                "SELECT status FROM spend_details WHERE reservation_id=?", (args.reservation,)
            ).fetchone()
            if row != ("uncertain",):
                raise ValueError("Only an uncertain reservation can be resolved")
            db.execute("UPDATE spend SET amount=? WHERE id=?", (args.actual_minor, args.reservation))
            db.execute(
                "UPDATE spend_details SET actual_minor=?,status='reconciled',usage_json=? "
                "WHERE reservation_id=?",
                (args.actual_minor, json.dumps({"source": "operator_provider_reconciliation"}), args.reservation),
            )
            db.commit()
        except Exception:
            db.rollback()
            raise
    finally:
        db.close()
    print(json.dumps({"reservation_id": args.reservation, "actual_minor": args.actual_minor, "status": "reconciled"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
