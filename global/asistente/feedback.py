"""Verify Meta webhook HMAC and queue allowlisted text for human review."""
from __future__ import annotations

import hashlib
import hmac
import json
import sqlite3

from state_store import initialize


def ingest(
    db: sqlite3.Connection,
    raw: bytes,
    signature: str,
    secret: str,
    allowed_sender: str,
    phone_id: str,
) -> int:
    if not secret or not allowed_sender or not phone_id:
        raise ValueError("Missing configuration")
    if not isinstance(raw, bytes) or not 0 < len(raw) <= 1_048_576:
        raise ValueError("Invalid payload size")
    if not isinstance(signature, str):
        raise ValueError("Invalid signature")
    expected = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        raise ValueError("Invalid signature")
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("entry"), list):
        raise ValueError("Invalid webhook payload")
    initialize(db)
    count = 0
    with db:
        for entry in data["entry"]:
            if not isinstance(entry, dict) or not isinstance(entry.get("changes"), list):
                continue
            for change in entry["changes"]:
                if not isinstance(change, dict) or not isinstance(change.get("value"), dict):
                    continue
                value = change["value"]
                metadata = value.get("metadata")
                if not isinstance(metadata, dict) or metadata.get("phone_number_id") != phone_id:
                    continue
                messages = value.get("messages", [])
                if not isinstance(messages, list):
                    continue
                for message in messages:
                    if not isinstance(message, dict) or message.get("from") != allowed_sender:
                        continue
                    if message.get("type") != "text" or not isinstance(message.get("text"), dict):
                        continue
                    identifier = message.get("id")
                    timestamp = message.get("timestamp")
                    body = message["text"].get("body")
                    if (
                        not isinstance(identifier, str)
                        or not 1 <= len(identifier) <= 512
                        or not isinstance(timestamp, (str, int))
                        or not str(timestamp).isdigit()
                        or len(str(timestamp)) > 20
                        or not isinstance(body, str)
                        or not body.strip()
                        or len(body) > 4096
                    ):
                        continue
                    count += db.execute(
                        "INSERT OR IGNORE INTO feedback VALUES (?,?,?,'pending_review')",
                        (identifier, str(timestamp), body),
                    ).rowcount
    return count
