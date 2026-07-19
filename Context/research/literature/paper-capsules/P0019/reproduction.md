# P0019 Reproduction audit

Access date: 2026-07-16.

## Frozen paper

- Paper: arXiv:2603.24465v1, PDF SHA-256 `384d6a3e5389d43abe7d99e785cc692bb358c3ae2356547c9b720bd1708e0ebb`.
- Lean: 4.26.0 (paper statement); Mathlib, Kimina server, LeanDex and Loogle revisions are not specified.

## What can be reconstructed

- Sorrifier Algorithm 1: compile, select primary error, find shortest overlapping block, replace line/body/block with `sorry`, recompile.
- 16 informal rounds x 3 verifier passes; one formalization attempt + up to four correction rounds; three-stage extract-assess validation.
- Benchmark lists, budgets, tables and prompts are embedded in the PDF.

## Missing pieces

- Mechanic code and exact GitHub URL (paper only says proofs are in a GitHub repository).
- Closed-model API snapshot, prices, prompts as executable files, seeds, parallelism and run logs.
- Mathlib/server/retrieval index revisions and exact benchmark Lean projects.
- Human labels for extracted-subgoal correctness and per-error traces.
- Independent reruns or confidence intervals.

## Minimum faithful reproduction

1. Freeze the 12 Putnam and selected 4 IMO theorem statements and Lean 4.26 environment.
2. Implement Sorrifier with one-edit/recompile cascade handling and no-progress termination.
3. Recreate Reasoner/Verifier/Prover prompts with a local open model before comparing API models.
4. Instrument every compiler call, subgoal, dropped premise, tree node, token, latency and dollar cost.
5. Compare full restart, same-context repair and formal decomposition under identical budgets.
6. Have Lean experts label extracted subgoal equivalence and context sufficiency.

Difficulty: **very high**; the paper supports a component reimplementation, not exact result reproduction.
