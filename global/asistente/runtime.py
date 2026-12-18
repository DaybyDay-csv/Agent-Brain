"""Transactional three-cycle review runner. Standard library only."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sqlite3
import subprocess
import sys
from typing import Any
from zoneinfo import ZoneInfo

from evidence import validate
from external_sources import load
from provider import call_openai_compatible, cost_minor, endpoint, positive_int, simulate
from source_reader import collect
from state_store import finish_run, open_state, reserve_run

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bin"))
from brain_registry import parse_entries

PHASES = {"morning": "manana", "midday": "tarde", "evening": "cierre"}
PROJECT_FILES = (
    "_index",
    "OBJECTIVES",
    "ROADMAP",
    "COMMITMENTS",
    "decisions",
    "BLOCKERS",
    "METRICS",
    "OPERATIONS",
    "BACKLOG",
)
GLOBAL_FILES = ("CICLO", "PORTFOLIO", "CAPACITY", "PRIORITIES", "WAITING-FOR", "FEEDBACK")
MAX_FILE_BYTES = 1_000_000
MAX_EVIDENCE_BYTES = 4_000_000


def git(root: pathlib.Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), *args], text=True, stderr=subprocess.DEVNULL
    ).strip()


def git_bytes(root: pathlib.Path, sha: str, path: str) -> bytes:
    if not re.fullmatch(r"[0-9a-f]{40,64}", sha):
        raise ValueError("Invalid revision")
    reference = f"{sha}:{path}"
    size = int(git(root, "cat-file", "-s", reference))
    if size > MAX_FILE_BYTES:
        raise ValueError(f"Evidence file too large: {path}")
    return subprocess.check_output(
        ["git", "-C", str(root), "cat-file", "blob", reference], stderr=subprocess.DEVNULL
    )


def build_context(
    root: pathlib.Path, sha: str, entries: list[dict[str, Any]]
) -> tuple[dict[str, str], dict[str, Any], list[str], list[str]]:
    sources: dict[str, str] = {}
    catalog: dict[str, Any] = {}
    missing: list[str] = []
    projects = [entry["id"] for entry in entries if entry["status"] == "active"]
    for name in GLOBAL_FILES:
        path = f"global/{name}.md"
        try:
            sources[path] = git_bytes(root, sha, path).decode("utf-8")
        except (subprocess.CalledProcessError, ValueError, UnicodeDecodeError):
            missing.append(path)
    for project in projects:
        for name in PROJECT_FILES:
            path = f"brain/{project}/{name}.md"
            try:
                text = git_bytes(root, sha, path).decode("utf-8")
            except (subprocess.CalledProcessError, ValueError, UnicodeDecodeError):
                missing.append(path)
                continue
            sources[path] = text
            catalog[f"{sha}:{path}"] = {
                "project_id": project,
                "path": path,
                "revision": sha,
                "text": text,
                "verification": "pinned_git_record",
            }
    session_catalog = collect(root, sha, entries)
    overlap = set(catalog) & set(session_catalog)
    if overlap:
        raise ValueError("Evidence collision")
    catalog.update(session_catalog)
    return sources, catalog, sorted(set(missing)), sorted(session_catalog)


def previous_reviews(db: sqlite3.Connection, review_id: str) -> list[dict[str, Any]]:
    previous = []
    rows = db.execute(
        """
        SELECT report FROM runs
        WHERE status='finished' AND id<>?
        ORDER BY substr(id,1,10) DESC,
          CASE substr(id,12) WHEN 'evening' THEN 3 WHEN 'midday' THEN 2 ELSE 1 END DESC
        LIMIT 10
        """,
        (review_id,),
    )
    for (raw,) in rows:
        if not raw or len(raw.encode("utf-8")) > MAX_FILE_BYTES:
            continue
        try:
            item = json.loads(raw)
        except json.JSONDecodeError:
            continue
        previous.append(
            {key: item.get(key) for key in ("review_id", "cutoff", "coverage", "status", "brain_sha", "draft")}
        )
    return previous


def validate_prices(config: dict[str, Any], now: dt.datetime) -> tuple[dict[str, Any], int]:
    model = config["model"]
    budget = config["budget"]
    prices = budget["verified_price_table"]
    if not isinstance(prices, dict) or prices.get("model") != model.get("routine"):
        raise ValueError("Price model mismatch")
    if prices.get("currency") != budget.get("currency"):
        raise ValueError("Price currency mismatch")
    if dt.date.fromisoformat(prices["valid_until"]) < now.date():
        raise ValueError("Expired prices")
    limit = budget.get("monthly_limit_minor")
    if type(limit) is not int or limit < 0:
        raise ValueError("Invalid monthly budget")
    # Validate both prices before making a reservation.
    cost_minor(0, 0, prices)
    return prices, limit


def reserve_budget(
    db: sqlite3.Connection,
    reservation_id: str,
    period: str,
    amount: int,
    limit: int,
) -> bool:
    db.execute("BEGIN IMMEDIATE")
    try:
        if db.execute("SELECT 1 FROM spend_details WHERE status='uncertain' LIMIT 1").fetchone():
            raise ValueError("Reconcile uncertain provider spend before any new paid call")
        used = db.execute("SELECT COALESCE(SUM(amount),0) FROM spend WHERE period=?", (period,)).fetchone()[0]
        if used + amount > limit:
            db.rollback()
            return False
        db.execute("INSERT INTO spend VALUES (?,?,?)", (reservation_id, period, amount))
        db.execute(
            "INSERT INTO spend_details VALUES (?,?,NULL,'reserved',NULL)",
            (reservation_id, amount),
        )
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


def reconcile_spend(
    db: sqlite3.Connection, reservation_id: str, actual: int, usage: dict[str, int]
) -> None:
    with db:
        db.execute("UPDATE spend SET amount=? WHERE id=?", (actual, reservation_id))
        db.execute(
            "UPDATE spend_details SET actual_minor=?,status='reconciled',usage_json=? WHERE reservation_id=?",
            (actual, json.dumps(usage), reservation_id),
        )


def mark_spend_uncertain(db: sqlite3.Connection, reservation_id: str) -> None:
    with db:
        db.execute(
            "UPDATE spend_details SET status='uncertain' WHERE reservation_id=? AND actual_minor IS NULL",
            (reservation_id,),
        )


def execute_review(
    db: sqlite3.Connection,
    root: pathlib.Path,
    phase: str,
    config: dict[str, Any],
    now: dt.datetime,
    review_id: str,
    attempt: int,
    reservation_id: str,
) -> dict[str, Any]:
    sha = git(root, "rev-parse", "HEAD")
    entries = parse_entries(git_bytes(root, sha, "index.jsonl"))
    projects = [entry["id"] for entry in entries if entry["status"] == "active"]
    sources, catalog, missing, session_ids = build_context(root, sha, entries)
    external = config.get("external_snapshots", {})
    if external.get("enabled") is True:
        try:
            directory = pathlib.Path(external["directory"]).expanduser().resolve()
            if directory.is_relative_to(root) or directory.stat().st_mode & 0o077:
                raise ValueError("Snapshots must be private")
            imported = load(
                directory,
                set(projects),
                set(external["allowed_sources"]),
            )
            if set(imported) & set(catalog):
                raise ValueError("Evidence collision")
            catalog.update(imported)
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
            missing.append("external snapshots unavailable or invalid")
    if len(catalog) > 1000 or len(json.dumps({"sources": sources, "catalog": catalog}, ensure_ascii=False).encode("utf-8")) > MAX_EVIDENCE_BYTES:
        raise ValueError("Evidence limit exceeded")
    previous = previous_reviews(db, review_id)
    report: dict[str, Any] = {
        "review_id": review_id,
        "phase": phase,
        "attempt": attempt,
        "cutoff": now.isoformat(),
        "brain_sha": sha,
        "coverage": "PARTIAL" if missing else "COMPLETE",
        "missing": sorted(set(missing)),
        "sources": sorted(sources),
        "session_evidence": session_ids,
        "status": "basic",
        "provider": None,
        "projects": projects,
        "human_verification": "PENDING",
    }
    provider_name = config.get("model", {}).get("provider")
    if provider_name is None:
        return report
    if provider_name == "simulated":
        report["provider"] = "simulated"
        report["draft"] = validate(simulate(review_id, projects, catalog), catalog, set(projects))
        report["draft"]["simulated"] = True
        report["status"] = "simulated_human_review_required"
        return report
    if provider_name != "openai_compatible":
        raise ValueError("Unsupported model provider")
    if config.get("permissions", {}).get("paid_calls") is not True:
        report["status"] = "paid_calls_disabled"
        return report
    model = config["model"]
    prompt = (
        git_bytes(root, sha, "global/prompts/common.md").decode("utf-8")
        + "\n"
        + git_bytes(root, sha, f"global/prompts/{PHASES[phase]}.md").decode("utf-8")
    )
    payload = json.dumps(
        {
            "evidence": sources,
            "session_catalog": catalog,
            "previous_runtime_reviews": previous,
            "context": report,
        },
        ensure_ascii=False,
    )
    if len(payload.encode("utf-8")) > MAX_EVIDENCE_BYTES:
        raise ValueError("Evidence byte limit exceeded")
    overhead = model.get("overhead_tokens")
    if type(overhead) is not int or overhead < 0:
        raise ValueError("Invalid token overhead")
    output = positive_int(model.get("max_output_tokens"), "Output token limit")
    # Byte-level BPE never needs more input tokens than bytes. This bound must
    # still be confirmed for the selected provider before enabling paid calls.
    input_bound = len(payload.encode("utf-8")) + len(prompt.encode("utf-8")) + overhead
    if input_bound > positive_int(model.get("max_input_tokens"), "Input token limit"):
        raise ValueError("Input token limit exceeded")
    prices, limit = validate_prices(config, now)
    reservation = cost_minor(input_bound, output, prices)
    endpoint(model.get("endpoint"), model.get("allowed_hosts"))
    api_key = os.environ.get("BRAIN_MODEL_API_KEY", "")
    period = now.strftime("%Y-%m")
    if not reserve_budget(db, reservation_id, period, reservation, limit):
        report["status"] = "budget_blocked"
        report["spend"] = {"reserved_minor": 0, "monthly_limit_minor": limit}
        return report
    if not api_key:
        # No request was attempted: remove only this preflight reservation.
        with db:
            db.execute("DELETE FROM spend_details WHERE reservation_id=?", (reservation_id,))
            db.execute("DELETE FROM spend WHERE id=?", (reservation_id,))
        raise ValueError("BRAIN_MODEL_API_KEY is required")
    report["spend"] = {"reserved_minor": reservation, "monthly_limit_minor": limit}
    try:
        draft, usage = call_openai_compatible(model, api_key, prompt, payload)
        actual = cost_minor(usage["input"], usage["output"], prices)
        reconcile_spend(db, reservation_id, actual, usage)
        report["draft"] = validate(draft, catalog, set(projects))
        report["status"] = "reference_checked_human_review_required"
        report["provider"] = provider_name
        report["spend"]["actual_minor"] = actual
    except Exception as error:
        mark_spend_uncertain(db, reservation_id)
        report["status"] = "model_failed_reservation_retained"
        report["spend"]["reconciliation"] = "uncertain"
        report["error_type"] = type(error).__name__
    return report


def parse_now(value: str | None, timezone: ZoneInfo) -> dt.datetime:
    if value is None:
        return dt.datetime.now(timezone)
    parsed = dt.datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("--now must include a timezone offset")
    return parsed.astimezone(timezone)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=list(PHASES))
    parser.add_argument("--config", required=True)
    parser.add_argument("--state", required=True)
    parser.add_argument("--retry", action="store_true", help="Retry an inspected failed or abandoned run")
    parser.add_argument("--now", help="ISO timestamp with offset, for synthetic tests")
    args = parser.parse_args(argv)
    try:
        config_path = pathlib.Path(args.config).expanduser()
        if config_path.stat().st_size > MAX_FILE_BYTES:
            raise ValueError("Configuration too large")
        config = json.loads(config_path.read_text(encoding="utf-8"))
        timezone = ZoneInfo(config["timezone"])
        now = parse_now(args.now, timezone)
        review_id = f"{now.date().isoformat()}-{args.phase}"
        db = open_state(args.state, root=ROOT)
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error, json.JSONDecodeError) as error:
        print(f"Configuration/state error: {error}", file=sys.stderr)
        return 2
    try:
        try:
            attempt, reservation_id = reserve_run(db, review_id, args.retry)
        except ValueError as error:
            print(str(error), file=sys.stderr)
            return 2
        report: dict[str, Any] = {
            "review_id": review_id,
            "phase": args.phase,
            "attempt": attempt,
            "cutoff": now.isoformat(),
            "brain_sha": None,
            "coverage": "PARTIAL",
            "missing": ["execution failed before source collection"],
            "sources": [],
            "session_evidence": [],
            "status": "failed",
            "provider": None,
            "projects": [],
            "human_verification": "PENDING",
        }
        error_type = None
        try:
            report = execute_review(
                db, ROOT, args.phase, config, now, review_id, attempt, reservation_id
            )
        except Exception as error:
            error_type = type(error).__name__
            report["error_type"] = error_type
        finish_run(db, review_id, attempt, report, error_type)
        print(json.dumps(report, ensure_ascii=False))
        return 1 if error_type else 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
