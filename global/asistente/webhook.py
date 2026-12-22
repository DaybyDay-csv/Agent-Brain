"""Loopback WhatsApp receiver; deploy behind a constrained TLS proxy."""
from __future__ import annotations

import hmac
import json
import os
import pathlib
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from feedback import ingest
from state_store import open_state

ROOT = pathlib.Path(__file__).resolve().parents[2]
STATE = pathlib.Path(os.environ["BRAIN_STATE"]).expanduser().resolve()
SECRET = os.environ["BRAIN_WA_APP_SECRET"]
VERIFY = os.environ["BRAIN_WA_VERIFY_TOKEN"]
SENDER = os.environ["BRAIN_WA_RECIPIENT"]
PHONE = os.environ["BRAIN_WA_PHONE_ID"]
if not all((SECRET, VERIFY, SENDER, PHONE)):
    raise SystemExit("Missing credentials")


class Handler(BaseHTTPRequestHandler):
    def reply(self, status: int, body: bytes = b"") -> None:
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        url = urlsplit(self.path)
        if url.path != "/whatsapp":
            return self.reply(404)
        query = parse_qs(url.query)
        if query.get("hub.mode") == ["subscribe"] and hmac.compare_digest(
            query.get("hub.verify_token", [""])[0], VERIFY
        ):
            return self.reply(200, query.get("hub.challenge", [""])[0].encode())
        self.reply(403)

    def do_POST(self) -> None:
        if self.path != "/whatsapp":
            return self.reply(404)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1_048_576:
                return self.reply(413)
            self.connection.settimeout(10)
            raw = self.rfile.read(length)
            if len(raw) != length:
                return self.reply(400)
            db = open_state(STATE, root=ROOT)
            try:
                ingest(db, raw, self.headers.get("X-Hub-Signature-256", ""), SECRET, SENDER, PHONE)
            finally:
                db.close()
            self.reply(200)
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            self.reply(400)
        except (OSError, sqlite3.Error):
            self.reply(503)

    def log_message(self, *args: object) -> None:
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8766), Handler).serve_forever()
