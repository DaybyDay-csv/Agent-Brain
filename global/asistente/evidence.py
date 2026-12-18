"""Validate structured model claims against the authorized evidence catalog."""
from __future__ import annotations

import re
from typing import Any


def text(item: dict[str, Any]) -> None:
    if not isinstance(item.get("text"), str) or not item["text"].strip() or len(item["text"]) > 10_000:
        raise ValueError("Invalid claim text")


def validate(report: Any, catalog: dict[str, Any], project_ids: set[str]) -> dict[str, Any]:
    if not isinstance(report, dict) or set(report) != {"facts", "recommendations", "questions"}:
        raise ValueError("Report must contain exactly facts, recommendations and questions")
    for key in ("facts", "recommendations", "questions"):
        if not isinstance(report[key], list) or len(report[key]) > 100:
            raise ValueError("Invalid list: " + key)
    for fact in report["facts"]:
        if not isinstance(fact, dict) or set(fact) != {"project_id", "text", "evidence_ids"}:
            raise ValueError("Invalid fact fields")
        if fact["project_id"] not in project_ids:
            raise ValueError("Unknown project")
        text(fact)
        refs = fact["evidence_ids"]
        if not isinstance(refs, list) or not 1 <= len(refs) <= 20:
            raise ValueError("Missing evidence")
        for ref in refs:
            if (
                not isinstance(ref, str)
                or ref not in catalog
                or not isinstance(catalog[ref], dict)
                or catalog[ref].get("project_id") != fact["project_id"]
            ):
                raise ValueError("Invalid evidence reference")
    for recommendation in report["recommendations"]:
        if not isinstance(recommendation, dict) or set(recommendation) != {"project_id", "text"}:
            raise ValueError("Invalid recommendation fields")
        if recommendation["project_id"] not in project_ids:
            raise ValueError("Unknown project")
        text(recommendation)
    question_ids: set[str] = set()
    for question in report["questions"]:
        if not isinstance(question, dict) or set(question) != {"question_id", "project_id", "text"}:
            raise ValueError("Invalid question fields")
        question_id = question["question_id"]
        if (
            not isinstance(question_id, str)
            or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,200}", question_id)
            or question_id in question_ids
            or question["project_id"] not in project_ids
        ):
            raise ValueError("Invalid question")
        question_ids.add(question_id)
        text(question)
    return {
        "reference_validation": "passed",
        "semantic_validation": "human_review_required",
        "report": report,
    }
