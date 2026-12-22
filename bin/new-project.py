"""Register a project in a private checkout. Never commit or push."""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

from brain_registry import parse_entries

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("id")
    parser.add_argument("name")
    parser.add_argument("--alias", action="append", default=[])
    parser.add_argument("--workspace-key", action="append", default=[])
    parser.add_argument("--activate", action="store_true", help="Explicitly activate instead of proposed")
    parser.add_argument("--confirm-private", action="store_true")
    args = parser.parse_args()
    if not args.confirm_private:
        parser.error("Verify private repository visibility first")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", args.id):
        parser.error("Invalid project ID")
    values = [args.name, *args.alias, *args.workspace_key]
    if any(not value.strip() or len(value) > 200 or any(ord(c) < 32 for c in value) for value in values):
        parser.error("Invalid project name, alias or workspace key")
    folded = [value.casefold() for value in values]
    if len(folded) != len(set(folded)):
        parser.error("Duplicate project name, alias or workspace key")
    if subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain"], text=True).strip():
        parser.error("Clean checkout required")
    registry = ROOT / "index.jsonl"
    original = registry.read_bytes()
    entries = parse_entries(original)
    target = ROOT / "brain" / args.id
    if target.exists() or any(entry["id"] == args.id for entry in entries):
        parser.error("Project already exists")
    existing_names = {
        value.casefold()
        for entry in entries
        for value in (entry["id"], entry["name"], *entry.get("aliases", []))
    }
    if existing_names & {args.name.casefold(), *map(str.casefold, args.alias)}:
        parser.error("Ambiguous project name or alias")
    existing_workspaces = {
        value.casefold() for entry in entries for value in entry.get("workspace_keys", [])
    }
    if existing_workspaces & set(map(str.casefold, args.workspace_key)):
        parser.error("Workspace key already mapped")
    entry = {
        "id": args.id,
        "name": args.name,
        "path": "brain/" + args.id,
        "status": "active" if args.activate else "proposed",
    }
    if args.alias:
        entry["aliases"] = args.alias
    if args.workspace_key:
        entry["workspace_keys"] = args.workspace_key
    updated = original
    if updated and not updated.endswith(b"\n"):
        updated += b"\n"
    updated += (json.dumps(entry, ensure_ascii=False) + "\n").encode("utf-8")
    shutil.copytree(ROOT / "brain" / "_template", target)
    temporary = None
    try:
        descriptor, temporary = tempfile.mkstemp(prefix="index.", dir=ROOT)
        with os.fdopen(descriptor, "wb") as output:
            output.write(updated)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, registry)
    except Exception:
        if temporary is not None:
            pathlib.Path(temporary).unlink(missing_ok=True)
        shutil.rmtree(target)
        raise
    print(json.dumps(entry, ensure_ascii=False))
    print("Project created. Fill its documents and global/PORTFOLIO.md; review and commit explicitly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
