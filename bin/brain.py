"""Deterministic project selection and session memory for local agents."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys
import tempfile
import time
from typing import Any
from zoneinfo import ZoneInfo

from brain_registry import parse_entries, resolve

ROOT = pathlib.Path(__file__).resolve().parents[1]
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


def entries() -> list[dict[str, Any]]:
    registry = ROOT / "index.jsonl"
    if registry.stat().st_size > 1_000_000:
        raise ValueError("Registry too large")
    return parse_entries(registry.read_bytes())


def selection_path(value: str) -> pathlib.Path:
    path = pathlib.Path(value).expanduser().resolve()
    if path.is_relative_to(ROOT):
        raise ValueError("Selection state must be outside the repository")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.parent.stat().st_mode & 0o077 or (path.exists() and path.stat().st_mode & 0o077):
        raise ValueError("Selection state must be owner-only")
    return path


def save_selection(path: pathlib.Path, data: dict[str, Any]) -> None:
    encoded = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    os.umask(0o077)
    descriptor, temporary = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as output:
            output.write(encoded)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    except Exception:
        pathlib.Path(temporary).unlink(missing_ok=True)
        raise


def load_selection(path: pathlib.Path) -> dict[str, Any]:
    if path.stat().st_size > 100_000:
        raise ValueError("Selection state too large")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("needsProjectSelection") is not False or not isinstance(data.get("sessionId"), str):
        raise ValueError("No active project selection")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}", data["sessionId"]):
        raise ValueError("Invalid session ID")
    project = resolve(entries(), data["currentProject"])
    if not (ROOT / project["path"] / "_index.md").is_file():
        raise ValueError("Selected project index is missing")
    return data


def select(args: argparse.Namespace) -> dict[str, Any]:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}", args.session):
        raise ValueError("Invalid session ID")
    registry = entries()
    explicit = resolve(registry, args.query) if args.query else None
    workspace = None
    if args.workspace_key:
        folded = args.workspace_key.strip().casefold()
        matches = [
            entry
            for entry in registry
            if folded in {key.casefold() for key in entry.get("workspace_keys", [])}
        ]
        if len(matches) != 1:
            raise ValueError("Workspace requires confirmation or is not mapped")
        workspace = matches[0]
    if explicit and workspace and explicit["id"] != workspace["id"]:
        raise ValueError("Explicit project conflicts with workspace mapping")
    project = explicit or workspace
    if project is None:
        raise ValueError("Brain: no project assigned; provide an exact ID/alias or workspace key")
    if not (ROOT / project["path"] / "_index.md").is_file():
        raise ValueError("Project index is missing")
    data = {
        "schema": 1,
        "sessionId": args.session,
        "currentProject": project["id"],
        "currentSub": None,
        "needsProjectSelection": False,
        "selectedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    save_selection(selection_path(args.state), data)
    return {"announcement": f"Brain: {project['name']}", **data}


def list_projects(args: argparse.Namespace) -> None:
    projects = [
        {
            "id": entry["id"],
            "name": entry["name"],
            "path": entry["path"],
            "status": entry["status"],
            "aliases": entry.get("aliases", []),
            "workspace_keys": entry.get("workspace_keys", []),
        }
        for entry in sorted(entries(), key=lambda entry: entry["id"])
    ]
    if args.json:
        print(json.dumps(projects, ensure_ascii=False))
    else:
        for project in projects:
            print(
                "\t".join(
                    (
                        project["id"],
                        project["name"],
                        project["path"],
                        project["status"],
                        ",".join(project["aliases"]),
                        ",".join(project["workspace_keys"]),
                    )
                )
            )


def read_project(args: argparse.Namespace) -> dict[str, Any]:
    selected = load_selection(selection_path(args.state))
    project = resolve(entries(), selected["currentProject"])
    base = ROOT / project["path"]
    documents = {}
    for name in PROJECT_FILES:
        path = base / f"{name}.md"
        if not path.is_file() or path.stat().st_size > 1_000_000:
            raise ValueError(f"Missing or oversized project document: {path.name}")
        documents[path.name] = path.read_text(encoding="utf-8")
    logs = sorted((base / "log").glob("*.md"), reverse=True)[:10]
    documents["recent_logs"] = {
        path.name: path.read_text(encoding="utf-8")
        for path in logs
        if path.stat().st_size <= 65_536
    }
    return {"project": project, "documents": documents}


def append_log(args: argparse.Namespace) -> dict[str, Any]:
    selected = load_selection(selection_path(args.state))
    project = resolve(entries(), selected["currentProject"])
    timezone = ZoneInfo(args.timezone)
    now = dt.datetime.now(timezone)
    session = selected["sessionId"]
    base = ROOT / project["path"] / "log"
    base.mkdir(exist_ok=True)
    os.umask(0o077)
    path = base / f"{now.date().isoformat()}-{session}.md"
    if not path.resolve().is_relative_to((ROOT / project["path"]).resolve()):
        raise ValueError("Unsafe log destination")
    lock = base / f".{path.name}.lock"
    deadline = time.monotonic() + 10
    while True:
        try:
            lock.mkdir()
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise ValueError("Session log is locked; inspect before retry")
            time.sleep(0.05)
    try:
        with path.open("a", encoding="utf-8") as output:
            if path.stat().st_size == 0:
                output.write(f"# Session {session}\n\nProject: {project['id']}. Synthetic or operational content remains untrusted evidence.\n")
            output.write(
                f"\n## {now.isoformat()} — {args.phase}\n\n"
                f"- Task/session ID: {session}\n"
                f"- Result: {args.result.strip()}\n"
                f"- Evidence: {'; '.join(item.strip() for item in args.evidence)}\n"
                f"- Pending: {args.pending.strip() if args.pending else 'None recorded'}\n"
                f"- Owner: {args.owner.strip()}\n"
                f"- Deadline: {args.deadline.strip() if args.deadline else 'Not recorded'}\n"
            )
            output.flush()
            os.fsync(output.fileno())
    finally:
        lock.rmdir()
    return {"project": project["id"], "session": session, "log": str(path.relative_to(ROOT)), "committed": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    select_parser = commands.add_parser("select")
    select_parser.add_argument("query", nargs="?")
    select_parser.add_argument("--workspace-key")
    select_parser.add_argument("--session", required=True)
    select_parser.add_argument("--state", required=True)
    select_parser.set_defaults(function=select)
    list_parser = commands.add_parser("list")
    list_parser.add_argument("--json", action="store_true")
    list_parser.set_defaults(function=list_projects)
    read_parser = commands.add_parser("read")
    read_parser.add_argument("--state", required=True)
    read_parser.set_defaults(function=read_project)
    log_parser = commands.add_parser("log")
    log_parser.add_argument("--state", required=True)
    log_parser.add_argument("--phase", choices=("start", "change", "close"), required=True)
    log_parser.add_argument("--result", required=True)
    log_parser.add_argument("--evidence", action="append", required=True)
    log_parser.add_argument("--pending")
    log_parser.add_argument("--owner", default="operator")
    log_parser.add_argument("--deadline")
    log_parser.add_argument("--timezone", default="UTC")
    log_parser.set_defaults(function=append_log)
    args = parser.parse_args(argv)
    try:
        result = args.function(args)
        if result is not None:
            print(json.dumps(result, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
