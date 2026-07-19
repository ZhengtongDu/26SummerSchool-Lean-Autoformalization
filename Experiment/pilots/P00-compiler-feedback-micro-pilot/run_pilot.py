from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Experiment/agent_harness"))

from lean_agent_harness.runner import run_suite  # noqa: E402


if __name__ == "__main__":
    pilot = Path(__file__).resolve().parent
    summary = run_suite(
        pilot / "data/tasks.jsonl",
        pilot / "fixtures/responses.jsonl",
        pilot / "runs/offline-fixture",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
