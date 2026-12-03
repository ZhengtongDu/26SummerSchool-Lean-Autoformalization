from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from lean_agent_harness.clients import FixtureModelClient, ReplayModelClient
from lean_agent_harness.diagnostics import classify_message, parse_lean_diagnostics
from lean_agent_harness.conditions import NLLEAN50_FOUR_CONDITIONS, get_condition
from lean_agent_harness.nllean50 import require_frozen_references
from lean_agent_harness.evaluator import semantic_cell
from lean_agent_harness.lean_runner import LeanRunner
from lean_agent_harness.models import LeanObservation, ModelResponse, PromptTask, TaskRecord
from lean_agent_harness.runner import run_suite, run_task
from lean_agent_harness.trajectory import TrajectoryStore


ROOT = Path(__file__).resolve().parents[3]
PILOT = ROOT / "Experiment/pilots/P00-compiler-feedback-micro-pilot"


def load_jsonl(path: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


class ClassificationTests(unittest.TestCase):
    def test_known_categories(self) -> None:
        cases = {
            "unexpected token 'x'; expected ':'": "parser_error",
            "Unknown identifier foo": "unknown_identifier_or_import",
            "failed to synthesize instance of type class": "typeclass_inference",
            "declaration has metavariables": "unsolved_metavariable",
            "application type mismatch": "type_mismatch",
            "Tactic `rfl` failed": "tactic_failure",
        }
        for message, expected in cases.items():
            self.assertEqual(classify_message(message)[0], expected)

    def test_semantic_cells(self) -> None:
        self.assertEqual(semantic_cell(True, "true"), "V+F")
        self.assertEqual(semantic_cell(True, "false"), "V-F")
        self.assertEqual(semantic_cell(False, "true"), "notV+F")
        self.assertEqual(semantic_cell(False, "unknown"), "UNKNOWN")

    def test_diagnostic_code_keeps_location(self) -> None:
        diagnostics = parse_lean_diagnostics(
            "Candidate.lean:2:8: error(lean.unknownIdentifier): Unknown constant `x`\n",
            1,
        )
        self.assertEqual(diagnostics[0].line, 2)
        self.assertEqual(diagnostics[0].column, 8)
        self.assertEqual(diagnostics[0].category, "unknown_identifier_or_import")
    def test_nllean50_four_conditions_are_distinct(self) -> None:
        self.assertEqual(len(NLLEAN50_FOUR_CONDITIONS), 4)
        bare = get_condition("bare_llm")
        no_mcp = get_condition("codex_5_6_without_lean_mcp")
        with_mcp = get_condition("codex_5_6_with_lean_mcp")
        m2f = get_condition("m2f_adapter")
        self.assertFalse(bare.lean_mcp_enabled)
        self.assertFalse(no_mcp.lean_mcp_enabled)
        self.assertTrue(with_mcp.lean_mcp_enabled)
        self.assertFalse(m2f.lean_mcp_enabled)
        self.assertTrue(m2f.m2f_orchestration)
        self.assertEqual(
            (bare.max_rounds, no_mcp.max_rounds, with_mcp.max_rounds, m2f.max_rounds),
            (1, 1, 4, 4),
        )

    def test_nllean50_score_gate_fails_closed_before_references_exist(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "not score-ready"):
            require_frozen_references()



class FailurePathTests(unittest.TestCase):
    class BoundaryClient:
        def __init__(self) -> None:
            self.seen: PromptTask | None = None

        def generate(
            self, task: PromptTask, observation: LeanObservation | None
        ) -> ModelResponse:
            self.seen = task
            return ModelResponse("invalid fixture")

    class FakeLean:
        def __init__(self, category: str = "parser_error", timed_out: bool = False) -> None:
            self.category = category
            self.timed_out = timed_out

        def compile(self, source: str) -> LeanObservation:
            return LeanObservation(
                success=False,
                exit_code=124 if self.timed_out else 1,
                stdout="fixture compiler failure",
                stderr="",
                diagnostics=[],
                primary_category=self.category,
                elapsed_ms=1.0,
                timed_out=self.timed_out,
            )

    def setUp(self) -> None:
        self.task = TaskRecord("EDGE", "edge case", "theorem edge : True := True.intro")

    def test_budget_exhaustion(self) -> None:
        responses = [
            {"text": f"candidate {index}", "faithful": "unknown"}
            for index in range(4)
        ]
        result = run_task(
            self.task,
            "compiler_feedback",
            FixtureModelClient(responses),
            self.FakeLean(),  # type: ignore[arg-type]
            TrajectoryStore(),
        )
        self.assertEqual(result.stop_reason, "budget_exhausted")
        self.assertEqual(result.compile_calls, 4)

    def test_repeated_loop_stops_early(self) -> None:
        responses = [
            {"text": "same invalid candidate", "faithful": "unknown"},
            {"text": "same invalid candidate", "faithful": "unknown"},
        ]
        result = run_task(
            self.task,
            "compiler_feedback",
            FixtureModelClient(responses),
            self.FakeLean(),  # type: ignore[arg-type]
            TrajectoryStore(),
        )
        self.assertEqual(result.stop_reason, "repeated_loop")
        self.assertEqual(result.compile_calls, 2)

    def test_timeout_is_preserved(self) -> None:
        result = run_task(
            self.task,
            "one_shot",
            FixtureModelClient([{"text": "candidate", "faithful": "unknown"}]),
            self.FakeLean(category="timeout", timed_out=True),  # type: ignore[arg-type]
            TrajectoryStore(),
        )
        self.assertEqual(result.primary_error, "timeout")
        self.assertEqual(result.semantic_cell, "UNKNOWN")

    def test_model_client_receives_only_prompt_task(self) -> None:
        client = self.BoundaryClient()
        run_task(
            self.task,
            "one_shot",
            client,
            self.FakeLean(),  # type: ignore[arg-type]
            TrajectoryStore(),
        )
        self.assertIsInstance(client.seen, PromptTask)
        visible = client.seen.to_dict()  # type: ignore[union-attr]
        self.assertEqual(
            set(visible),
            {
                "task_id",
                "track",
                "nl_statement",
                "nl_proof",
                "imports",
                "context_id",
                "output_contract",
            },
        )
        self.assertFalse({"gold_statement", "risk_tags", "notes"} & set(visible))


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="p00-tests-")
        cls.output = Path(cls.temp.name)
        cls.summary = run_suite(
            PILOT / "data/tasks.jsonl",
            PILOT / "fixtures/responses.jsonl",
            cls.output,
        )
        cls.events = load_jsonl(cls.output / "trajectories.jsonl")
        cls.metrics = load_jsonl(cls.output / "item_metrics.jsonl")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_all_gold_statements_elaborate(self) -> None:
        lean = LeanRunner()
        for row in load_jsonl(PILOT / "data/tasks.jsonl"):
            observation = lean.compile(str(row["gold_statement"]))
            self.assertTrue(observation.success, row["task_id"])

    def test_notice_and_counts(self) -> None:
        self.assertEqual(self.summary["notice"], ["NO_REAL_MODEL_CALLS", "NO_EMPIRICAL_CLAIMS"])
        self.assertEqual(self.summary["conditions"]["one_shot"]["items"], 12)
        self.assertEqual(self.summary["conditions"]["compiler_feedback"]["valid"], 12)

    def test_same_initial_candidate_across_conditions(self) -> None:
        generates = [event for event in self.events if event["kind"] == "generate" and event["round"] == 0]
        for task_id in {event["task_id"] for event in generates}:
            hashes = {event["payload"]["candidate_hash"] for event in generates if event["task_id"] == task_id}
            self.assertEqual(len(hashes), 1, task_id)

    def test_replay_preserves_candidate_sequence_and_result(self) -> None:
        task_row = next(row for row in load_jsonl(PILOT / "data/tasks.jsonl") if row["task_id"] == "T03")
        prior = [event for event in self.events if event["task_id"] == "T03" and event["condition"] == "compiler_feedback"]
        store = TrajectoryStore()
        result = run_task(
            TaskRecord.from_dict(task_row),
            "compiler_feedback",
            ReplayModelClient(prior),
            LeanRunner(),
            store,
        )
        old_hashes = [event["payload"]["candidate_hash"] for event in prior if event["kind"] == "generate"]
        new_hashes = [event.payload["candidate_hash"] for event in store.events if event.kind == "generate"]
        self.assertEqual(old_hashes, new_hashes)
        self.assertTrue(result.valid)

    def test_raw_diagnostics_are_retained(self) -> None:
        failed = next(
            event for event in self.events
            if event["kind"] == "compile" and not event["payload"]["observation"]["success"]
        )
        observation = failed["payload"]["observation"]
        self.assertTrue(observation["stdout"] or observation["stderr"])
        self.assertTrue(observation["diagnostics"])


if __name__ == "__main__":
    unittest.main()
