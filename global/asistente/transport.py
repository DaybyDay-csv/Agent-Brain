"""Explicit WhatsApp template notification; no automatic retries."""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import urllib.request

from provider import request_json
from state_store import open_state

ROOT = pathlib.Path(__file__).resolve().parents[2]
ELIGIBLE_STATUSES = {"simulated_human_review_required", "reference_checked_human_review_required"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--review", required=True)
    parser.add_argument("--approve", required=True)
    args = parser.parse_args()
    if args.approve != args.review or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}-(morning|midday|evening)", args.review
    ):
        parser.error("Explicit approval required")
    config = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    if (
        config.get("permissions", {}).get("send_messages") is not True
        or config.get("transport", {}).get("enabled") is not True
        or config.get("transport", {}).get("provider") != "whatsapp"
        or os.environ.get("BRAIN_SEND_ENABLED") != "true"
    ):
        parser.error("Sending disabled by configuration or environment")
    db = open_state(args.state, root=ROOT, create=False)
    try:
        row = db.execute("SELECT report FROM runs WHERE id=? AND status='finished'", (args.review,)).fetchone()
        if not row:
            parser.error("Unknown review")
        report = json.loads(row[0])
        if report.get("status") not in ELIGIBLE_STATUSES or report.get("coverage") != "COMPLETE":
            parser.error("Only complete, reference-checked reviews can be announced")
        phone = os.environ.get("BRAIN_WA_PHONE_ID", "")
        recipient = os.environ.get("BRAIN_WA_RECIPIENT", "")
        version = os.environ.get("BRAIN_WA_GRAPH_VERSION", "")
        template = os.environ.get("BRAIN_WA_TEMPLATE", "")
        language = os.environ.get("BRAIN_WA_LANGUAGE", "")
        token = os.environ.get("BRAIN_WA_TOKEN", "")
        if (
            not re.fullmatch(r"\d+", phone)
            or not re.fullmatch(r"\d{7,15}", recipient)
            or not re.fullmatch(r"v\d+\.\d+", version)
            or not re.fullmatch(r"[a-z0-9_]{1,128}", template)
            or not re.fullmatch(r"[a-z]{2,3}(?:_[A-Z]{2})?", language)
            or not token
        ):
            parser.error("Invalid transport configuration")
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient,
            "type": "template",
            "template": {
                "name": template,
                "language": {"code": language},
                "components": [{"type": "body", "parameters": [{"type": "text", "text": args.review}]}],
            },
        }
        db.execute("BEGIN IMMEDIATE")
        try:
            if not db.execute(
                "INSERT OR IGNORE INTO deliveries VALUES (?, 'reserved', NULL)", (args.review,)
            ).rowcount:
                db.rollback()
                parser.error("Already reserved; inspect delivery")
            db.commit()
        except Exception:
            db.rollback()
            raise
        try:
            request = urllib.request.Request(
                f"https://graph.facebook.com/{version}/{phone}/messages",
                data=json.dumps(payload).encode(),
                headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
            )
            result = request_json(request, timeout=30)
            provider_id = result["messages"][0]["id"]
            if not isinstance(provider_id, str) or not provider_id:
                raise ValueError("Invalid provider receipt")
            with db:
                db.execute(
                    "UPDATE deliveries SET status='accepted',provider_id=? WHERE id=?",
                    (provider_id, args.review),
                )
        except Exception:
            with db:
                db.execute("UPDATE deliveries SET status='uncertain' WHERE id=?", (args.review,))
            parser.error("Delivery uncertain; do not retry automatically")
    finally:
        db.close()
    print("Provider accepted notification; delivery not confirmed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
