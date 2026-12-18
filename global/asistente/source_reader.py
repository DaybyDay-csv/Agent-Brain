"""Read published session evidence from an immutable Git revision."""
from __future__ import annotations

import pathlib
import re
import subprocess
from typing import Any

MAX_LOG_BYTES = 65_536


def collect(root: pathlib.Path, sha: str, entries: list[dict[str, Any]]) -> dict[str, Any]:
    if not re.fullmatch(r"[0-9a-f]{40,64}", sha):
        raise ValueError("Invalid revision")

    def git(*args: str) -> bytes:
        return subprocess.check_output(
            ["git", "-C", str(root), *args], stderr=subprocess.DEVNULL
        )

    catalog = {}
    for entry in entries:
        if entry["status"] != "active":
            continue
        project = entry["id"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", project) or entry["path"] != "brain/" + project:
            raise ValueError("Invalid project")
        prefix = entry["path"] + "/log/"
        paths = git("ls-tree", "-r", "--name-only", "-z", sha, "--", prefix).decode().split("\0")
        for path in paths:
            if not path.startswith(prefix) or not re.fullmatch(
                r"\d{4}-\d{2}-\d{2}-[A-Za-z0-9_-]+\.md", path[len(prefix) :]
            ):
                continue
            reference = f"{sha}:{path}"
            if int(git("cat-file", "-s", reference)) > MAX_LOG_BYTES:
                raise ValueError("Oversized log; review manually")
            raw = git("cat-file", "blob", reference)
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError as error:
                raise ValueError("Session logs must be UTF-8") from error
            evidence_id = f"{sha}:{path}"
            catalog[evidence_id] = {
                "project_id": project,
                "path": path,
                "revision": sha,
                "text": text,
                "date_hint": path[len(prefix) :][:10],
                "verification": "pinned_git_record",
            }
    return catalog
