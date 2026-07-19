from __future__ import annotations

import re

from .models import Diagnostic


HEADER = re.compile(
    r"^(?P<file>.*?):(?P<line>\d+):(?P<column>\d+):\s+"
    r"(?P<severity>error|warning|information)(?:\([^)]*\))?:\s*(?P<message>.*)$"
)


def classify_message(message: str) -> tuple[str, str]:
    lower = message.lower()
    rules = [
        (("unexpected token", "unexpected end of input", "expected token"), "parser_error", "parser"),
        (("unknown identifier", "unknown constant", "invalid field notation"), "unknown_identifier_or_import", "elaboration"),
        (("failed to synthesize", "type class instance problem"), "typeclass_inference", "elaboration"),
        (("declaration has metavariables", "contains metavariables", "unsolved metavariable", "failed to infer type of theorem"), "unsolved_metavariable", "elaboration"),
        (("type mismatch", "application type mismatch", "function expected"), "type_mismatch", "typecheck"),
        (("unsolved goals", "tactic 'rfl' failed", "tactic `rfl` failed", "tactic execution"), "tactic_failure", "proof"),
        (("declaration uses 'sorry'", "declaration uses `sorry`"), "sorry_warning", "kernel"),
    ]
    for needles, category, stage in rules:
        if any(needle in lower for needle in needles):
            return category, stage
    return "other_lean_error", "unknown"


def parse_lean_diagnostics(output: str, exit_code: int) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    current: dict[str, object] | None = None

    def finish() -> None:
        nonlocal current
        if current is None:
            return
        message = "\n".join(current.pop("parts")).strip()  # type: ignore[arg-type]
        category, stage = classify_message(message)
        diagnostics.append(
            Diagnostic(message=message, category=category, stage=stage, **current)  # type: ignore[arg-type]
        )
        current = None

    for line in output.splitlines():
        match = HEADER.match(line)
        if match:
            finish()
            current = {
                "severity": match.group("severity"),
                "line": int(match.group("line")),
                "column": int(match.group("column")),
                "raw": line,
                "parts": [match.group("message")],
            }
        elif current is not None:
            current["parts"].append(line)  # type: ignore[union-attr]
    finish()

    if exit_code != 0 and not diagnostics and output.strip():
        message = output.strip()
        category, stage = classify_message(message)
        diagnostics.append(
            Diagnostic(
                severity="error",
                message=message,
                category=category,
                stage=stage,
                raw=message,
            )
        )
    return diagnostics
