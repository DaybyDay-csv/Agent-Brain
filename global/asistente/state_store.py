"""Owner-only SQLite state shared by the assistant components."""
from __future__ import annotations

import json
import os
import pathlib
import sqlite3
import time
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
RETRYABLE_STATUSES = {
    "failed",
    "budget_blocked",
    "model_failed_reservation_retained",
    "paid_calls_disabled",
}


def state_path(state: str | os.PathLike[str], root: pathlib.Path = ROOT) -> pathlib.Path:
    path = pathlib.Path(state).expanduser().resolve()
    root = root.resolve()
    if path.is_relative_to(root):
        raise ValueError("State must be outside the repository")
    return path


def open_state(
    state: str | os.PathLike[str], *, root: pathlib.Path = ROOT, create: bool = True
) -> sqlite3.Connection:
    directory = state_path(state, root)
    os.umask(0o077)
    if create:
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    info = directory.stat()
    if not directory.is_dir() or info.st_mode & 0o077:
        raise ValueError("State directory must be owner-only")
    if hasattr(os, "getuid") and info.st_uid != os.getuid():
        raise ValueError("State directory must belong to the current user")
    database = directory / "runtime.sqlite"
    if database.is_symlink() or (not create and not database.is_file()):
        raise ValueError("Safe existing state database required")
    if database.exists() and database.stat().st_mode & 0o077:
        raise ValueError("State database must be owner-only")
    connection = sqlite3.connect(database, timeout=30)
    connection.execute("PRAGMA busy_timeout=30000")
    connection.execute("PRAGMA foreign_keys=ON")
    deadline = time.monotonic() + 30
    try:
        while True:
            try:
                mode = connection.execute("PRAGMA journal_mode").fetchone()[0]
                if mode.lower() != "wal":
                    connection.execute("PRAGMA journal_mode=WAL").fetchone()
                initialize(connection)
                return connection
            except sqlite3.OperationalError as error:
                if "locked" not in str(error).lower() or time.monotonic() >= deadline:
                    raise
                time.sleep(0.05)
    except Exception:
        connection.close()
        raise


def initialize(db: sqlite3.Connection) -> None:
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS runs(
            id TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            report TEXT
        );
        CREATE TABLE IF NOT EXISTS run_attempts(
            review_id TEXT NOT NULL,
            attempt INTEGER NOT NULL,
            status TEXT NOT NULL,
            reservation_id TEXT,
            error TEXT,
            PRIMARY KEY(review_id, attempt)
        );
        CREATE TABLE IF NOT EXISTS spend(
            id TEXT PRIMARY KEY,
            period TEXT NOT NULL,
            amount INTEGER NOT NULL CHECK(amount >= 0)
        );
        CREATE TABLE IF NOT EXISTS spend_details(
            reservation_id TEXT PRIMARY KEY,
            reserved_minor INTEGER NOT NULL,
            actual_minor INTEGER,
            status TEXT NOT NULL,
            usage_json TEXT
        );
        CREATE TABLE IF NOT EXISTS feedback(
            id TEXT PRIMARY KEY,
            received TEXT NOT NULL,
            body TEXT NOT NULL,
            status TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS feedback_links(
            message_id TEXT PRIMARY KEY,
            review_id TEXT NOT NULL,
            question_id TEXT
        );
        CREATE TABLE IF NOT EXISTS deliveries(
            id TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            provider_id TEXT
        );
        """
    )
    columns = {row[1] for row in db.execute("PRAGMA table_info(feedback_links)")}
    if "question_id" not in columns:
        db.execute("ALTER TABLE feedback_links ADD COLUMN question_id TEXT")
    db.commit()


def reserve_run(db: sqlite3.Connection, review_id: str, retry: bool) -> tuple[int, str]:
    """Reserve one attempt atomically; completed successful reviews are immutable."""
    db.execute("BEGIN IMMEDIATE")
    try:
        row = db.execute("SELECT status, report FROM runs WHERE id=?", (review_id,)).fetchone()
        if row is None:
            db.execute("INSERT INTO runs VALUES (?, 'reserved', NULL)", (review_id,))
        else:
            if not retry:
                raise ValueError("Run already reserved; inspect state before retry")
            retryable = row[0] == "abandoned"
            if row[0] == "finished" and row[1]:
                retryable = json.loads(row[1]).get("status") in RETRYABLE_STATUSES
            if not retryable:
                raise ValueError("Only abandoned or failed runs can be retried")
            db.execute("UPDATE runs SET status='reserved', report=NULL WHERE id=?", (review_id,))
        attempt = db.execute(
            "SELECT COALESCE(MAX(attempt), 0) + 1 FROM run_attempts WHERE review_id=?",
            (review_id,),
        ).fetchone()[0]
        if db.execute("SELECT 1 FROM spend WHERE id=?", (review_id,)).fetchone():
            attempt = max(attempt, 2)
        reservation_id = review_id if attempt == 1 else f"{review_id}#{attempt}"
        db.execute(
            "INSERT INTO run_attempts VALUES (?, ?, 'reserved', ?, NULL)",
            (review_id, attempt, reservation_id),
        )
        db.commit()
        return attempt, reservation_id
    except Exception:
        db.rollback()
        raise


def finish_run(
    db: sqlite3.Connection,
    review_id: str,
    attempt: int,
    report: dict[str, Any],
    error: str | None = None,
) -> None:
    with db:
        db.execute(
            "UPDATE runs SET status='finished', report=? WHERE id=? AND status='reserved'",
            (json.dumps(report, ensure_ascii=False), review_id),
        )
        db.execute(
            "UPDATE run_attempts SET status='finished', error=? WHERE review_id=? AND attempt=?",
            (error, review_id, attempt),
        )
