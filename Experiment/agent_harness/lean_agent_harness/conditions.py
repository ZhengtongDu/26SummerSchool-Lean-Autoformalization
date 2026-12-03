"""Explicit evaluation conditions for NLLEAN50 and the legacy micro-pilot."""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ConditionSpec:
    condition_id: str
    label: str
    model_surface: str
    lean_mcp_enabled: bool
    compiler_feedback_visible: bool
    m2f_orchestration: bool
    max_rounds: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


CONDITIONS = {
    "one_shot": ConditionSpec(
        "one_shot", "legacy one-shot", "fixture", False, False, False, 1
    ),
    "compiler_feedback": ConditionSpec(
        "compiler_feedback", "legacy compiler-feedback", "fixture", False, True, False, 4
    ),
    "bare_llm": ConditionSpec(
        "bare_llm", "Bare LLM", "general_model", False, False, False, 1
    ),
    "codex_5_6_without_lean_mcp": ConditionSpec(
        "codex_5_6_without_lean_mcp",
        "Codex 5.6 without Lean MCP",
        "general_commercial_model",
        False,
        False,
        False,
        1,
    ),
    "codex_5_6_with_lean_mcp": ConditionSpec(
        "codex_5_6_with_lean_mcp",
        "Codex 5.6 with Lean MCP",
        "general_commercial_model",
        True,
        True,
        False,
        4,
    ),
    "m2f_adapter": ConditionSpec(
        "m2f_adapter",
        "M2F reproduction adapter",
        "custom_agent_pipeline",
        False,
        True,
        True,
        4,
    ),
}
NLLEAN50_FOUR_CONDITIONS = (
    "bare_llm",
    "codex_5_6_without_lean_mcp",
    "codex_5_6_with_lean_mcp",
    "m2f_adapter",
)


def get_condition(condition_id: str) -> ConditionSpec:
    try:
        return CONDITIONS[condition_id]
    except KeyError as exc:
        raise ValueError(f"unknown evaluation condition: {condition_id}") from exc
