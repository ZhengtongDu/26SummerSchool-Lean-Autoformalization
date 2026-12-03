from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .clients import FixtureModelClient, ModelClient
from .conditions import NLLEAN50_FOUR_CONDITIONS, get_condition
from .evaluator import aggregate, semantic_cell
from .lean_runner import LeanRunner
from .models import Budget, Candidate, RunResult, TaskRecord
from .policy import CompilerFeedbackPolicy
from .trajectory import TrajectoryStore


def run_task(
    task: TaskRecord,
    condition: str,
    client: ModelClient,
    lean: LeanRunner,
    store: TrajectoryStore,
) -> RunResult:
    spec = get_condition(condition)
    max_rounds = spec.max_rounds
    budget = Budget(max_rounds, max_rounds, max_rounds)
    policy = CompilerFeedbackPolicy()
    observation = None
    parent_hash = None
    final_candidate = None
    final_annotation: dict[str, Any] = {"faithful": "unknown"}
    stop_reason = "budget_exhausted"
    seen_failures: set[tuple[str, str]] = set()
    store.append(task.task_id, condition, 0, "condition", spec.to_dict())
    prompt_task = task.to_prompt_task()

    for round_number in range(max_rounds):
        if not budget.can_generate() or not budget.can_compile():
            break
        try:
            response = client.generate(prompt_task, observation)
        except IndexError:
            stop_reason = "fixture_exhausted"
            break
        budget.generation_calls += 1
        candidate = Candidate(
            task_id=task.task_id,
            condition=condition,
            round=round_number,
            text=response.text,
            parent_hash=parent_hash,
            annotation=response.annotation,
        )
        final_candidate = candidate
        final_annotation = response.annotation
        store.append(
            task.task_id,
            condition,
            round_number,
            "generate",
            {
                "candidate": candidate.text,
                "candidate_hash": candidate.content_hash,
                "parent_hash": candidate.parent_hash,
                "annotation": candidate.annotation,
                "model_client": client.__class__.__name__,
            },
        )
        observation = lean.compile(candidate.text)
        budget.compile_calls += 1
        store.append(
            task.task_id,
            condition,
            round_number,
            "compile",
            {
                "candidate_hash": candidate.content_hash,
                "observation": observation.to_dict(),
            },
        )
        if observation.success:
            stop_reason = "accepted_valid"
            break
        failure_state = (candidate.content_hash, observation.primary_category)
        if failure_state in seen_failures:
            stop_reason = "repeated_loop"
            break
        seen_failures.add(failure_state)
        if not spec.compiler_feedback_visible:
            stop_reason = "tool_free_complete"
            break
        if not policy.should_repair(observation, budget):
            stop_reason = "budget_exhausted"
            break
        store.append(
            task.task_id,
            condition,
            round_number,
            "repair",
            policy.action(observation),
        )
        parent_hash = candidate.content_hash

    assert final_candidate is not None and observation is not None
    faithful = str(final_annotation.get("faithful", "unknown"))
    result = RunResult(
        task_id=task.task_id,
        condition=condition,
        valid=observation.success,
        faithful=faithful,
        semantic_cell=semantic_cell(observation.success, faithful),
        final_candidate_hash=final_candidate.content_hash,
        rounds=final_candidate.round + 1,
        generation_calls=budget.generation_calls,
        compile_calls=budget.compile_calls,
        stop_reason=stop_reason,
        primary_error=observation.primary_category,
    )
    store.append(
        task.task_id,
        condition,
        final_candidate.round,
        "stop",
        {"reason": stop_reason, "result": result.to_dict(), "budget": budget.to_dict()},
    )
    return result


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def run_suite(
    tasks_path: Path,
    fixtures_path: Path,
    output_dir: Path,
    lean: LeanRunner | None = None,
) -> dict[str, object]:
    tasks = [TaskRecord.from_dict(row) for row in _load_jsonl(tasks_path)]
    fixtures = {row["task_id"]: row["responses"] for row in _load_jsonl(fixtures_path)}
    lean = lean or LeanRunner()
    store = TrajectoryStore()
    results: list[RunResult] = []

    for task in tasks:
        responses = fixtures[task.task_id]
        for condition in ("one_shot", "compiler_feedback"):
            client = FixtureModelClient(responses)
            results.append(run_task(task, condition, client, lean, store))

    output_dir.mkdir(parents=True, exist_ok=True)
    store.write_jsonl(output_dir / "trajectories.jsonl")
    with (output_dir / "item_metrics.jsonl").open("w", encoding="utf-8") as handle:
        for result in results:
            handle.write(json.dumps(result.to_dict(), ensure_ascii=False) + "\n")
    summary = aggregate(results)
    summary["environment"] = {"lean": lean.version(), "network": "unused"}
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    with (output_dir / "failure_taxonomy.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["task_id", "condition", "primary_error", "valid", "stop_reason"])
        writer.writeheader()
        for result in results:
            writer.writerow({key: getattr(result, key) for key in writer.fieldnames})
    return summary

def run_four_condition_fixture_suite(
    tasks_path: Path,
    fixtures_path: Path,
    output_dir: Path,
    lean: LeanRunner | None = None,
) -> dict[str, object]:
    """Offline replay only. Never calls a provider or accesses a Lean MCP server."""
    tasks = [TaskRecord.from_dict(row) for row in _load_jsonl(tasks_path)]
    fixtures = {row["task_id"]: row["responses"] for row in _load_jsonl(fixtures_path)}
    lean = lean or LeanRunner()
    store = TrajectoryStore()
    results: list[RunResult] = []
    for task in tasks:
        responses = fixtures[task.task_id]
        for condition in NLLEAN50_FOUR_CONDITIONS:
            results.append(
                run_task(task, condition, FixtureModelClient(responses), lean, store)
            )
    output_dir.mkdir(parents=True, exist_ok=True)
    store.write_jsonl(output_dir / "trajectories.jsonl")
    with (output_dir / "item_metrics.jsonl").open("w", encoding="utf-8") as handle:
        for result in results:
            handle.write(json.dumps(result.to_dict(), ensure_ascii=False) + "\n")
    summary = aggregate(results)
    summary["environment"] = {
        "lean": lean.version(),
        "network": "unused",
        "providers": "fixtures_only",
    }
    summary["conditions"] = {
        condition: {
            **summary["conditions"][condition],
            "spec": get_condition(condition).to_dict(),
        }
        for condition in NLLEAN50_FOUR_CONDITIONS
    }
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return summary
