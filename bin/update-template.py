"""Apply public template files without touching operational memory or pushing."""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
ALLOWED_DIRECTORIES = (
    ".github",
    "bin",
    "docs",
    "examples",
    "brain/_template",
    "global/asistente",
    "global/n8n",
    "global/prompts",
)
ALLOWED_FILES = ("AGENTS.md", "README.md", ".gitignore", "brain/README.md", "global/README.md")
FORBIDDEN_SUFFIXES = (".sqlite", ".sqlite3", ".db", ".pem", ".key", ".p12", ".env", ".pyc", ".pyo")
SKIPPED_PARTS = {".git", "__pycache__", ".venv", ".local", ".private", "node_modules"}
MAX_FILE_BYTES = 4_000_000
MAX_TOTAL_BYTES = 20_000_000


def candidates(source: pathlib.Path) -> list[pathlib.Path]:
    files = [source / name for name in ALLOWED_FILES]
    for directory in ALLOWED_DIRECTORIES:
        base = source / directory
        if base.is_dir():
            files.extend(path for path in base.rglob("*") if path.is_file() or path.is_symlink())
    try:
        tracked = subprocess.check_output(
            ["git", "-C", str(source), "ls-files", "-z"], stderr=subprocess.DEVNULL
        )
        tracked_paths = {path.decode("utf-8") for path in tracked.split(b"\0") if path}
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError):
        tracked_paths = None
    return sorted(
        path
        for path in set(files)
        if not SKIPPED_PARTS.intersection(path.relative_to(source).parts)
        and path.name != ".DS_Store"
        and path.suffix.lower() not in FORBIDDEN_SUFFIXES
        and (tracked_paths is None or str(path.relative_to(source)) in tracked_paths)
    )


def validate_source(source: pathlib.Path) -> None:
    if not (source / "bin/brain-sync.sh").is_file() or "Agent-Brain" not in (source / "README.md").read_text(encoding="utf-8"):
        raise ValueError("Source is not an Agent-Brain template")
    if (source / "index.jsonl").read_bytes().strip():
        raise ValueError("Refusing to copy from an operational source with registered projects")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, help="Public template checkout or archive")
    parser.add_argument("--confirm-private", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not args.confirm_private:
        parser.error("Verify the target private repository first")
    if not args.dry_run and subprocess.check_output(
        ["git", "-C", str(ROOT), "status", "--porcelain"], text=True
    ).strip():
        parser.error("Clean checkout required")
    source = pathlib.Path(args.source).expanduser().resolve()
    validate_source(source)
    changes: list[tuple[pathlib.Path, bytes]] = []
    total = 0
    for item in candidates(source):
        if item.is_symlink() or not item.is_file() or item.suffix.lower() in FORBIDDEN_SUFFIXES:
            raise ValueError(f"Unsafe source file: {item}")
        relative = item.relative_to(source)
        size = item.stat().st_size
        if size > MAX_FILE_BYTES:
            raise ValueError(f"Template file too large: {relative}")
        total += size
        if total > MAX_TOTAL_BYTES:
            raise ValueError("Template update too large")
        destination = ROOT / relative
        if destination.is_symlink() or not destination.resolve().is_relative_to(ROOT):
            raise ValueError(f"Unsafe destination: {relative}")
        content = item.read_bytes()
        if not destination.exists() or destination.read_bytes() != content:
            changes.append((relative, content))
    if not args.dry_run:
        for relative, content in changes:
            destination = ROOT / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            descriptor, temporary = tempfile.mkstemp(prefix=destination.name + ".", dir=destination.parent)
            try:
                with os.fdopen(descriptor, "wb") as output:
                    output.write(content)
                    output.flush()
                    os.fsync(output.fileno())
                os.replace(temporary, destination)
            except Exception:
                pathlib.Path(temporary).unlink(missing_ok=True)
                raise
    try:
        revision = subprocess.check_output(
            ["git", "-C", str(source), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        revision = None
    print(
        json.dumps(
            {
                "source_revision": revision,
                "changed_files": [str(path) for path, _ in changes],
                "applied": not args.dry_run,
                "committed": False,
                "preserved": ["index.jsonl", "brain/<projects>", "global operational memory", "private state"],
                "note": "Review the diff and upstream removals manually; commit and publish explicitly.",
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
