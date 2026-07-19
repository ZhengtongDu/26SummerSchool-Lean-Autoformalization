from __future__ import annotations

import json
from pathlib import Path

from .models import AgentEvent


class TrajectoryStore:
    def __init__(self) -> None:
        self.events: list[AgentEvent] = []

    def append(
        self,
        task_id: str,
        condition: str,
        round_number: int,
        kind: str,
        payload: dict[str, object],
    ) -> AgentEvent:
        event = AgentEvent(
            seq=len(self.events),
            task_id=task_id,
            condition=condition,
            round=round_number,
            kind=kind,
            payload=payload,
        )
        self.events.append(event)
        return event

    def write_jsonl(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as handle:
            for event in self.events:
                handle.write(json.dumps(event.to_dict(), ensure_ascii=False) + "\n")
