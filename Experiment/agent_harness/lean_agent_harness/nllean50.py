"""NLLEAN50-specific score gate.

This module deliberately contains no provider client. It only proves that the
benchmark's evaluator-only reference surface is frozen before an outer runner
is allowed to start a score-producing run.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from .conditions import NLLEAN50_FOUR_CONDITIONS, get_condition


WORKSPACE = Path(__file__).resolve().parents[3]
DEFAULT_BENCHMARK_ROOT = WORKSPACE / "Experiment" / "benchmarks" / "NLLEAN50"


def require_frozen_references(
    benchmark_root: Path = DEFAULT_BENCHMARK_ROOT,
) -> dict[str, object]:
    """Fail closed unless all NLLEAN50 references pass the v4.29.1 gate."""
    validator = benchmark_root / "tools" / "validate_benchmark.py"
    result = subprocess.run(
        [sys.executable, str(validator), "--require-frozen"],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if result.returncode != 0:
        excerpt = result.stdout.strip().replace("\n", " | ")
        raise RuntimeError(
            "NLLEAN50 is not score-ready: "
            + (excerpt[:1000] if excerpt else "validator returned non-zero")
        )
    return {
        "benchmark_root": str(benchmark_root),
        "validator_output": result.stdout.strip(),
        "conditions": [get_condition(item).to_dict() for item in NLLEAN50_FOUR_CONDITIONS],
    }
