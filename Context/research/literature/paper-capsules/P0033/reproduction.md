# P0033 Reproduction Audit

## Frozen sources

- Paper: arXiv:2602.17016v1, PDF read on 2026-07-16.
- M2F repository: commit `bd0826bf41081efc02173259752cd912d7d88f0f`.
- ReasBook artifact: `optpku/ReasBook` commit `7aee054dff16f8f701137e6dc01e6b04c224d596`.
- Artifact repositories: `YuanheZ/ErdosGraham` `c084fe629b057870b2ef8eb0a1f16c3e05eead53`; `YuanheZ/Erdos1196` `1e960723d96f1375f1b959b6fab656042d90513b`; `YuanheZ/Prim` `a303f6bd23bb8f29a833d1d70327528359180995`.

## Environment audit

Paper: Lean `v4.26.0-rc2`, Mathlib revision not stated. ReasBook public manifest: Lean `v4.26.0`, Mathlib `2df2f015...`. ErdosGraham: Lean `v4.28.0`, Mathlib `8f9d9cff...`; Erdos1196/Prim: Lean `v4.30.0-rc2`, Mathlib `5450b53e...`. These revision differences must be treated as artifact evolution, not a successful reproduction of the paper run.

## Availability audit

M2F's public tree has examples and generated snapshots but no orchestrator implementation, prompts, run configs, logs, or environment lock. ReasBook contains extensive generated Lean sources and build scripts. Thus the output artifact is inspectable, but the trajectory and cost claims are not replayable.

## Minimum faithful reproduction

1. Release source JSON, preprocessing scripts, exact prompts/model ID, and audit ledger.
2. Pin one toolchain/Mathlib manifest for all corpora and build the generated projects.
3. Reimplement VerifyFile/VeriRefine with exact `K=3`, `R=10`, `C=21` and local scopes.
4. Compare same-base one-shot, iterative, no-replan, and full systems under matched calls/tokens.
5. Publish per-target trajectories, diffs, compiler calls, LSP calls, token counts, and semantic labels.

Verdict: **public artifacts are inspectable; the claimed agent experiment is not directly reproducible**.

