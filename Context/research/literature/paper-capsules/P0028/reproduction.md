# P0028 Reproduction Audit

## Frozen sources

- Paper: arXiv:2606.02588v1, read as PDF on 2026-07-16.
- Dataset metadata: Kaggle `formalmath/lean-gap`, version 7, accessed 2026-07-16.
- Elaboration environment in paper: `leanprover/lean4:v4.29.1`, Mathlib `5e932f9`.

## Availability

The Kaggle artifact is real and exposes `Formal/`, `manifest.jsonl`, `stats.json`, and `checksums`, but account/subscription access is required. The source textbook scan and Mathpix transformation history are not included. No code repository is named.

## Replayable portion

With Kaggle access, one can pin the manifest, run Lean elaboration at the stated toolchain, and reproduce C1-C11 checks. Exact model comparisons require provider snapshots, prompts, sampling parameters, and the Codex retry harness, which are not fully released.

## Protocol corrections required

Treat the 430 reviewed items as the only semantic gold set. Keep the 1,966-source evaluation separate. Report single-shot and compiler-loop results under equal token/compiler/wall-clock budgets. Do not use Claude Opus labels as gold without expert calibration.

Verdict: **dataset is usable with access; headline model results are only partially reproducible**.

