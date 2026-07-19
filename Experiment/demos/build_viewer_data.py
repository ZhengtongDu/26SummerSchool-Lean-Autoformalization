from __future__ import annotations

import json
from pathlib import Path


def build(source: Path, target: Path) -> None:
    events = [json.loads(line) for line in source.read_text().splitlines() if line.strip()]
    payload = json.dumps(events, ensure_ascii=False, separators=(",", ":"))
    target.write_text(f"window.TRAJECTORY_DATA={payload};\n", encoding="utf-8")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    build(
        root / "Experiment/pilots/P00-compiler-feedback-micro-pilot/runs/offline-fixture/trajectories.jsonl",
        Path(__file__).resolve().parent / "trajectory-viewer/trajectory-data.js",
    )
