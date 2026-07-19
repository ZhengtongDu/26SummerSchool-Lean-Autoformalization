from __future__ import annotations

from collections import Counter
from typing import Iterable

from .models import RunResult


def semantic_cell(valid: bool, faithful: str) -> str:
    normalized = faithful.lower()
    if normalized not in {"true", "false"}:
        return "UNKNOWN"
    if valid and normalized == "true":
        return "V+F"
    if valid and normalized == "false":
        return "V-F"
    if not valid and normalized == "true":
        return "notV+F"
    return "notV-F"


def aggregate(results: Iterable[RunResult]) -> dict[str, object]:
    rows = list(results)
    by_condition: dict[str, dict[str, object]] = {}
    for condition in sorted({row.condition for row in rows}):
        selected = [row for row in rows if row.condition == condition]
        cells = Counter(row.semantic_cell for row in selected)
        errors = Counter(row.primary_error for row in selected)
        by_condition[condition] = {
            "items": len(selected),
            "valid": sum(row.valid for row in selected),
            "cells": dict(sorted(cells.items())),
            "primary_errors": dict(sorted(errors.items())),
            "generation_calls": sum(row.generation_calls for row in selected),
            "compile_calls": sum(row.compile_calls for row in selected),
        }
    return {
        "notice": ["NO_REAL_MODEL_CALLS", "NO_EMPIRICAL_CLAIMS"],
        "conditions": by_condition,
    }
