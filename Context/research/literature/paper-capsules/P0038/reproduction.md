# P0038 Reproduction audit

Access date: 2026-07-16.

## Frozen sources

- Paper: arXiv:2607.09217v1, PDF SHA-256 `04d04178d9a15f3e21d50e38d7fff641317eab04b51fb3cd39675cf5b1faedc1`.
- OpenProver: `https://github.com/Kripner/openprover`, commit `e200251b34349ab6c34548d30319abde86cb6bc6`, MIT.
- ProofNet port currently audited: `https://github.com/Kripner/ProofNet`, commit `5da820b6510cd2a1d4237036d8227357cb9944d9`; Lean 4.27.0, Mathlib rev `a3a10db0e9d66acbebf76c5e6a135066525ac900`.

## Available pieces

Planner/Worker/Verifier loop, TUI, provider adapters, benchmark runners, Lean tools, on-disk run schema, and README commands are public. Figure 1/Algorithms 1-2 specify the abstract state and action protocol.

## Missing or drifting pieces

- Paper does not freeze OpenProver/ProofNet commit, exact 185-item list or benchmark split.
- Planner/worker prompts, model endpoint snapshots, temperature/reasoning settings and seeds are not reported.
- Hardware, parallelism, token accounting and Lean-call logs are absent.
- Current repository added ProofNet 4.27 support after paper version; it may not match Table 2.

## Minimum faithful replay

1. Pin both repositories and reconstruct the exact 185 theorem manifest from the paper run (or label it unavailable).
2. Run Kimi K2.5 and Leanstral with 100k output tokens/problem, recording all prompts, actions, workers, verifier calls, Lean calls and wall time.
3. Run linear-rollout baseline with identical model/provider, token budget and Lean verification allowance.
4. Add no-verifier, no-memory, no-retrieval, one-worker and planner-only ablations.
5. Repeat each condition with fixed seeds/endpoint snapshots and report paired confidence intervals.

Difficulty: **medium-high** for a qualitative/system replay, high for exact Table 2 numbers.
