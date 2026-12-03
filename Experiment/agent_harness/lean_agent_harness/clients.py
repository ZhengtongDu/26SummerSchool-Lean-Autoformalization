from __future__ import annotations

from collections.abc import Iterable
from typing import Protocol

from .models import LeanObservation, ModelResponse, PromptTask


class ModelClient(Protocol):
    def generate(
        self, task: PromptTask, observation: LeanObservation | None
    ) -> ModelResponse: ...


class FixtureModelClient:
    """Returns author-written candidates; it never opens a network connection."""

    def __init__(self, responses: Iterable[dict[str, object]]):
        self._responses = list(responses)
        self._cursor = 0

    @property
    def exhausted(self) -> bool:
        return self._cursor >= len(self._responses)

    def generate(
        self, task: PromptTask, observation: LeanObservation | None
    ) -> ModelResponse:
        if self.exhausted:
            raise IndexError(f"fixture exhausted for {task.task_id}")
        value = self._responses[self._cursor]
        self._cursor += 1
        annotation = {
            "faithful": value.get("faithful", "unknown"),
            "rationale": value.get("rationale", ""),
            "source": "fixture_author",
        }
        return ModelResponse(text=str(value["text"]), annotation=annotation)


class ReplayModelClient:
    """Replays candidate text from prior generate events."""

    def __init__(self, events: Iterable[dict[str, object]]):
        self._responses = [
            ModelResponse(
                text=str(event["payload"]["candidate"]),  # type: ignore[index]
                annotation=dict(event["payload"].get("annotation", {})),  # type: ignore[index,union-attr]
            )
            for event in events
            if event.get("kind") == "generate"
        ]
        self._cursor = 0

    def generate(
        self, task: PromptTask, observation: LeanObservation | None
    ) -> ModelResponse:
        if self._cursor >= len(self._responses):
            raise IndexError(f"replay exhausted for {task.task_id}")
        response = self._responses[self._cursor]
        self._cursor += 1
        return response
