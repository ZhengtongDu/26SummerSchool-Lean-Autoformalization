# P0017 Reproduction audit

## Paper-reported contract

- Main configuration: Claude Opus 4.5, 32k thinking, at most 50 iterations, self-managed memory, LeanSearch and Tavily (Section 4.3, Table 1).
- Ablation configuration: Claude Opus 4.5, 10k thinking; 100 named PutnamBench tasks; two runs/component configuration and three full-system runs (Figure 2 caption; Appendix D).
- Proposer may make one round of parallel tool calls per iteration (Section 3).
- Acceptance requires compilation, no `sorry`/`admit`, no additional axiom/suggestion tactic, and LLM reviewer approval (Section 3).

## Repository verification

- **Separate source:** <https://github.com/Axiomatic-AI/ax-prover-base>
- **Access date:** 2026-07-16
- **Observed HEAD:** `822d598c8fb2c99e694bc88de0eb89391e7f1a88`
- **Observed tag:** `v0.1.1` -> `9a964226a8fb7227e0cc8df6b0fd6ae45dbc0d2d`
- **License:** AGPL-3.0
- **Status:** accessible, installable Python package; current default config has 50 iterations, one tool-call round, LeanSearch and web search. HEAD postdates the PDF and changes verifier/cheat-detection behavior. The PDF does not name a repository commit, so the exact experiment implementation is **unknown**.

## Dataset verification

PutnamBench, FATE, and LeanCat are external datasets. The paper lists the 100 ablation task identifiers in Appendix D, but does not freeze source revisions, Lean toolchains, Mathlib commits, or a machine-readable split file in the paper. Dataset downloadability was not conflated with code-repository availability. Exact reconstruction is therefore **unknown without additional author artifacts**.

## Supplement verification

Prompts, example trace, ablation list, error analysis, and token analysis are embedded in Appendices B-F. No independently versioned paper supplement or full trajectory dump is identified in the PDF. The public repository tree contains configs and notebooks, but their mapping to the reported run is not specified.

## Missing settings

- Exact Mathlib commit and benchmark commits.
- Temperature, top-p, retry policy, and API model snapshot beyond display names.
- Compiler timeout, wall-clock budget, total compiler calls, and hardware/backend details.
- Per-task seeds and full raw trajectories.
- Reviewer calibration and adversarial false-negative rate.
- Frozen LeanSearch index and Tavily results.

## Minimal faithful rerun

1. Freeze one Lean project revision and its `lean-toolchain`/`lake-manifest.json`.
2. Freeze a benchmark manifest and exclude the 100 architecture-development tasks from the final test when making held-out claims.
3. Pin code to an explicitly selected commit, model API snapshot, prompts, retrieval index, temperature, and retry policy.
4. Match token and compiler-call budgets across component ablations.
5. Save every prompt, tool call, compiler observation, memory update, reviewer decision, token count, and stop reason as JSONL.
6. Recompute Table 1-style success together with paired task-level statistics and semantic/statement audit.

## Reproduction risk

**Medium-high:** code is open, but the reported closed-model/search stack and unpinned formal environment prevent exact numerical reproduction.
