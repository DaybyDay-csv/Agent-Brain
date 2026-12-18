"""Read-only local installation checks; no credentials or remote calls."""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

from brain_registry import parse_entries

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-publish", action="store_true")
    args = parser.parse_args()
    checks = {
        "git": bool(shutil.which("git")),
        "bash": bool(shutil.which("bash")),
        "python_3_11": sys.version_info >= (3, 11),
        "registry": False,
        "template": (ROOT / "brain/_template/_index.md").is_file(),
        "git_checkout": False,
    }
    try:
        entries = parse_entries((ROOT / "index.jsonl").read_bytes())
        checks["registry"] = all(
            (ROOT / entry["path"] / "_index.md").is_file()
            and (ROOT / entry["path"]).resolve().is_relative_to(ROOT / "brain")
            for entry in entries
        )
    except (OSError, ValueError, KeyError, TypeError):
        pass
    if checks["git"]:
        checks["git_checkout"] = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
        ).returncode == 0
    optional = {name: bool(shutil.which(name)) for name in ("gh", "gitleaks")}
    ready = all(checks.values()) and (not args.require_publish or all(optional.values()))
    print(
        json.dumps(
            {
                "checks": checks,
                "publishing_tools": optional,
                "ready": ready,
                "private_visibility": "verify independently with gh repo view",
                "live_integrations": "not checked",
            },
            indent=2,
        )
    )
    return 0 if ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
