"""Shared registry parsing and exact project resolution."""
from __future__ import annotations

import json
import re
from typing import Any

STATUSES = {"proposed", "active", "paused", "archived"}


def parse_entries(raw: bytes) -> list[dict[str, Any]]:
    entries = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    identifiers: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Registry entries must be objects")
        project_id = entry.get("id")
        if (
            not isinstance(project_id, str)
            or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", project_id)
            or project_id in identifiers
            or entry.get("path") != "brain/" + project_id
            or entry.get("status") not in STATUSES
            or not isinstance(entry.get("name"), str)
            or not entry["name"].strip()
            or any(ord(character) < 32 for character in entry["name"])
        ):
            raise ValueError("Invalid project registry")
        for field in ("aliases", "workspace_keys"):
            values = entry.get(field, [])
            if not isinstance(values, list) or any(
                not isinstance(value, str) or not value.strip() or any(ord(c) < 32 for c in value)
                for value in values
            ):
                raise ValueError(f"Invalid {field}")
        identifiers.add(project_id)
    return entries


def exact_matches(entries: list[dict[str, Any]], query: str) -> list[dict[str, Any]]:
    folded = query.strip().casefold()
    if not folded:
        return []
    return [
        entry
        for entry in entries
        if folded in {
            entry["id"].casefold(),
            entry["name"].casefold(),
            *(alias.casefold() for alias in entry.get("aliases", [])),
        }
    ]


def resolve(entries: list[dict[str, Any]], query: str) -> dict[str, Any]:
    matches = exact_matches(entries, query)
    if len(matches) != 1:
        raise ValueError(
            "Project requires confirmation: " + ", ".join(entry["id"] for entry in matches)
            if matches
            else "Project not found"
        )
    return matches[0]
