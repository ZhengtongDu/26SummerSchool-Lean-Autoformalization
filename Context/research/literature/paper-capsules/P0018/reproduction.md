# P0018 Reproduction Audit

## Frozen sources

- Paper: arXiv:2606.05400v1, read as PDF on 2026-07-16.
- LeanMarathon: `e2febe2ce717ef5d8410909683f6f5b301bda4c2`.
- ErdosGraham: `c084fe629b057870b2ef8eb0a1f16c3e05eead53`.
- Erdos1196: `1e960723d96f1375f1b959b6fab656042d90513b`.
- Prim: `a303f6bd23bb8f29a833d1d70327528359180995`.

## What is available

The main repository contains runnable Python orchestration, four agent knowledge stores, fixed Codex configs, MCP servers, CI workflow, CLI, and tests. Artifact repos provide completed Lean sources and pinned `lean-toolchain`/`lake-manifest.json`.

## Environment recovery

- ErdosGraham: Lean 4.28.0; Mathlib `8f9d9cff6bd728b17a24e163c9402775d9e6a365`.
- Erdos1196/Prim: Lean 4.30.0-rc2; Mathlib `5450b53e5ddc75d46418fabb605edbf36bd0beb6`.
- Public configs: GPT-5.5, xhigh, 400K context, read-only, web disabled.

The paper's 258K description conflicts with the public config. Artifact repos lack visible licenses. Full session histories underlying costs are not frozen in the audited repository.

## Minimum faithful reproduction

1. Build each artifact at its pinned commit and report `lake build` plus `sorry`/axiom/native_decide scans.
2. Pin Codex CLI, MCP servers, model snapshot, context, sampling, retries, and tool-call budgets.
3. Replay one small target with full trajectory capture before a paper-scale run.
4. Add matched single-agent/no-memory/no-retrieval/no-reviewer baselines.
5. Add independent semantic source review and a fake-model adversarial test.

Verdict: **implementation and outputs are unusually inspectable, but the reported large runs remain expensive and only partially replayable**.

