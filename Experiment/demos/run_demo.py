from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "Experiment/agent_harness"
PILOT = ROOT / "Experiment/pilots/P00-compiler-feedback-micro-pilot"
sys.path.insert(0, str(HARNESS))

from lean_agent_harness.clients import FixtureModelClient  # noqa: E402
from lean_agent_harness.lean_runner import LeanRunner  # noqa: E402
from lean_agent_harness.models import TaskRecord  # noqa: E402
from lean_agent_harness.runner import run_task  # noqa: E402
from lean_agent_harness.trajectory import TrajectoryStore  # noqa: E402


def load_jsonl(path: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def inputs() -> tuple[dict[str, TaskRecord], dict[str, list[dict[str, object]]]]:
    tasks = {
        row["task_id"]: TaskRecord.from_dict(row)
        for row in load_jsonl(PILOT / "data/tasks.jsonl")
    }
    fixtures = {
        row["task_id"]: row["responses"]
        for row in load_jsonl(PILOT / "fixtures/responses.jsonl")
    }
    return tasks, fixtures


def diagnostics_demo() -> None:
    tasks, fixtures = inputs()
    lean = LeanRunner()
    print("task  valid  category                      first diagnostic")
    print("----  -----  ----------------------------  ----------------")
    for task_id in tasks:
        observation = lean.compile(str(fixtures[task_id][0]["text"]))
        message = next(
            (item.message.splitlines()[0] for item in observation.diagnostics if item.severity == "error"),
            "-",
        )
        print(f"{task_id:4}  {str(observation.success):5}  {observation.primary_category:28}  {message[:72]}")


def repair_demo() -> None:
    tasks, fixtures = inputs()
    store = TrajectoryStore()
    result = run_task(
        tasks["T03"],
        "compiler_feedback",
        FixtureModelClient(fixtures["T03"]),
        LeanRunner(),
        store,
    )
    for event in store.events:
        if event.kind == "generate":
            print(f"round {event.round}: generate {event.payload['candidate_hash'][:12]}")
        elif event.kind == "compile":
            obs = event.payload["observation"]
            print(f"round {event.round}: compile success={obs['success']} category={obs['primary_category']}")
        elif event.kind == "repair":
            print(f"round {event.round}: repair reason={event.payload['reason']}")
        elif event.kind == "stop":
            print(f"stop: {event.payload['reason']} cell={result.semantic_cell}")


def drift_demo() -> None:
    tasks, fixtures = inputs()
    lean = LeanRunner()
    for task_id in ("T08", "T09", "T10"):
        candidate = fixtures[task_id][0]
        observation = lean.compile(str(candidate["text"]))
        print(f"{task_id}: Lean valid={observation.success}; faithful={candidate['faithful']}")
        print(f"  {candidate['rationale']}")


def viewer_demo() -> None:
    from build_viewer_data import build

    target = Path(__file__).resolve().parent / "trajectory-viewer/trajectory-data.js"
    build(PILOT / "runs/offline-fixture/trajectories.jsonl", target)
    print(Path(__file__).resolve().parent / "trajectory-viewer/index.html")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an offline Lean agent demo")
    parser.add_argument("demo", choices=["diagnostics", "repair", "drift", "viewer", "all"])
    args = parser.parse_args()
    commands = {
        "diagnostics": diagnostics_demo,
        "repair": repair_demo,
        "drift": drift_demo,
        "viewer": viewer_demo,
    }
    if args.demo == "all":
        for name, command in commands.items():
            print(f"\n[{name}]")
            command()
    else:
        commands[args.demo]()


if __name__ == "__main__":
    main()
