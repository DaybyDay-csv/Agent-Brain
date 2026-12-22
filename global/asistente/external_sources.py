"""Import explicitly authorized local JSON snapshots; never fetch the network."""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
from typing import Any


def load(directory: pathlib.Path, allowed_projects: set[str], allowed_sources: set[str]) -> dict[str, Any]:
    root = pathlib.Path(directory).resolve()
    catalog: dict[str, Any] = {}
    files = sorted(root.glob("*.json"))
    if len(files) > 1000:
        raise ValueError("Too many snapshots")
    for path in files:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 1_048_576:
            raise ValueError("Unsafe snapshot")
        data = json.loads(path.read_bytes())
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            raise ValueError("Invalid snapshot")
        source = data.get("source")
        if not isinstance(source, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", source):
            raise ValueError("Invalid source")
        if source not in allowed_sources or len(data["items"]) > 1000:
            raise ValueError("Unauthorized source or too many items")
        for item in data["items"]:
            if not isinstance(item, dict):
                raise ValueError("Invalid evidence item")
            project = item.get("project_id")
            if project not in allowed_projects:
                raise ValueError("Unknown project")
            identifier = item.get("id")
            if not isinstance(identifier, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", identifier):
                raise ValueError("Invalid evidence ID")
            timestamp = dt.datetime.fromisoformat(item["observed_at"])
            if timestamp.tzinfo is None or timestamp.utcoffset() is None:
                raise ValueError("Timezone required")
            key = f"external:{source}:{identifier}"
            if key in catalog:
                raise ValueError("Duplicate evidence")
            body = item.get("text")
            if not isinstance(body, str) or not body.strip() or len(body) > 65_536:
                raise ValueError("Invalid text")
            catalog[key] = {
                "project_id": project,
                "text": body,
                "observed_at": timestamp.isoformat(),
                "source": source,
                "verification": "imported_unverified",
            }
    return catalog
