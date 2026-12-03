from __future__ import annotations

from dataclasses import asdict, dataclass, field
from hashlib import sha256
from typing import Any


SCHEMA_VERSION = "1.0"


def content_hash(text: str) -> str:
    return sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class PromptTask:
    """The complete task surface that a model client is allowed to observe."""

    task_id: str
    track: str
    nl_statement: str
    nl_proof: str | None = None
    imports: list[str] = field(default_factory=list)
    context_id: str | None = None
    output_contract: str = "Return Lean code only."

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TaskRecord:
    """Internal task record. Never pass this object to a model client."""

    task_id: str
    natural_language: str
    gold_statement: str
    imports: list[str] = field(default_factory=list)
    risk_tags: list[str] = field(default_factory=list)
    notes: str = ""
    track: str = "statement_theorem"
    nl_proof: str | None = None
    context_id: str | None = None
    output_contract: str = "Return Lean code only."

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "TaskRecord":
        return cls(**value)

    def to_prompt_task(self) -> PromptTask:
        return PromptTask(
            task_id=self.task_id,
            track=self.track,
            nl_statement=self.natural_language,
            nl_proof=self.nl_proof,
            imports=list(self.imports),
            context_id=self.context_id,
            output_contract=self.output_contract,
        )


@dataclass(frozen=True)
class Candidate:
    task_id: str
    condition: str
    round: int
    text: str
    parent_hash: str | None = None
    annotation: dict[str, Any] = field(default_factory=dict)

    @property
    def content_hash(self) -> str:
        return content_hash(self.text)


@dataclass(frozen=True)
class Diagnostic:
    severity: str
    message: str
    category: str
    stage: str
    line: int | None = None
    column: int | None = None
    raw: str = ""


@dataclass(frozen=True)
class LeanObservation:
    success: bool
    exit_code: int
    stdout: str
    stderr: str
    diagnostics: list[Diagnostic]
    primary_category: str
    elapsed_ms: float
    timed_out: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Budget:
    max_generation_calls: int
    max_compile_calls: int
    max_rounds: int
    generation_calls: int = 0
    compile_calls: int = 0

    def can_generate(self) -> bool:
        return self.generation_calls < self.max_generation_calls

    def can_compile(self) -> bool:
        return self.compile_calls < self.max_compile_calls

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


@dataclass(frozen=True)
class ModelResponse:
    text: str
    annotation: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentEvent:
    seq: int
    task_id: str
    condition: str
    round: int
    kind: str
    payload: dict[str, Any]
    schema_version: str = SCHEMA_VERSION

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class RunResult:
    task_id: str
    condition: str
    valid: bool
    faithful: str
    semantic_cell: str
    final_candidate_hash: str
    rounds: int
    generation_calls: int
    compile_calls: int
    stop_reason: str
    primary_error: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
