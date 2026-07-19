from __future__ import annotations

import argparse
import json
from pathlib import Path

from .lean_runner import LeanRunner
from .runner import run_suite


ROOT = Path(__file__).resolve().parents[3]
PILOT = ROOT / "Experiment/pilots/P00-compiler-feedback-micro-pilot"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the offline Lean agent harness")
    parser.add_argument("command", choices=["run", "compile", "version"])
    parser.add_argument("--source", type=Path)
    parser.add_argument("--output", type=Path, default=PILOT / "runs/offline-fixture")
    args = parser.parse_args()
    lean = LeanRunner()

    if args.command == "version":
        print(lean.version())
        return
    if args.command == "compile":
        if args.source is None:
            parser.error("compile requires --source")
        print(json.dumps(lean.compile(args.source.read_text()).to_dict(), ensure_ascii=False, indent=2))
        return
    summary = run_suite(
        PILOT / "data/tasks.jsonl",
        PILOT / "fixtures/responses.jsonl",
        args.output,
        lean,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
