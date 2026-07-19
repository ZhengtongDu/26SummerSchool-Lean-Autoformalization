# P0032 Reproduction audit

Access date: 2026-07-16.

## Frozen sources

- Paper: arXiv:2505.05758v5, PDF SHA-256 `fa485da98d0e0a227ddbd82232c071ed284854f28e91b9fd14ce6ae5146c258d`.
- Code: `https://github.com/aziksh-ospanov/APOLLO`, commit `b6d94e872d3efbeba321ac82d36ca330af5ebfe7`, MIT.
- REPL submodule: `0d0e88de2e5d5bebe311d5009f9f4c0b53d4377d`.
- Lean: `v4.17.0`; Mathlib: `5269898d6a51d047931107c8d72d934d8d5d3753`.

## Available pieces

Core repair code, configs, benchmark JSONL, requirements, toolchain and manifest are public. The paper provides module pseudocode, top-32 subproof sampling, recursion-depth studies, timeout and hardware notes.

## Remaining blockers

- Closed/API model snapshots and credentials.
- Exact prompts/decoding parameters for every base model and paper run.
- Per-theorem seed, trace, token count and compiler-call manifest.
- A single budget convention: Tables 5 and 6 count different problem subsets.
- Baselines rerun under the same Lean environment; many values are copied from original papers.
- Repository README and v5 PDF contain different Goedel-V2 token/gain snapshots.

## Minimum faithful replay

1. Build the pinned REPL/Mathlib environment and run repository tests.
2. Start with one open model and miniF2F-test; freeze all initial proofs before repair.
3. Run base, raw REPL rewrite, Syntax-only, AutoSolver-only, LLM-only and full APOLLO on identical inputs.
4. Log recursion tree, every compiler call, generated tokens, wall time and final proof hash.
5. Reproduce both all-problem and assisted-only budgets without mixing them.
6. Add a naturally occurring failure set before drawing general repair conclusions.

Difficulty: **medium-high**. The open implementation is substantially better specified than most agent papers, but exact headline runs depend on dynamic/API state.
