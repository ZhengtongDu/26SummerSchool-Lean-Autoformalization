# P0036 Reproduction audit

Access date: 2026-07-16.

## Frozen paper and local evidence

- Paper: arXiv:2606.28013v1, PDF SHA-256 `7e95fbfd143e4fa40f9b8c92d61e63cd787e573f24ccd2dfefd00584c63042a8`.
- Local PDF/text workspace: `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0036-signal-coverage/`.
- Lean: 4.19.0 via LeanInteract; pre-built Mathlib, exact commit not reported.

## What is specified

- Datasets: ProofNet# (186) and miniF2F-test (244).
- Subject models: DeepSeek V4-Pro, Qwen3.5-Plus, MiMo-v2.5-Pro; temperature 0 except N=4 Sample-Filter.
- Methods: Vanilla, Lean-Retry K=3, Sample-Filter N=4, SAF typed JSON IR with K=3 refinements and deterministic approximately 30-line IR-to-Lean translator.
- Judges: Claude Opus 4.7 cross-judge and GTED at threshold `tau=0.5`.
- Elaborator timeout: 60 seconds; JSONL resume; bootstrap 10,000 resamples with seed `20260512`; Wilson/Fisher tests and cross-cell fit.

## Missing pieces / blockers

- No public code/data URL, item-level candidate outputs, prompts, gold files, judge traces or supplementary-script locator was supplied in the PDF/arXiv source audit.
- Exact Mathlib pre-built image/commit, model/API revisions, token counts, hardware, concurrency, monetary cost and wall time are not reported.
- The 186-item ProofNet# gold set contains two formalization bugs identified by the authors; corrected gold files are not released.
- Opus and GTED are not an expert label set; GTED can penalize equivalent surface rewrites and its recall is not established.

## Minimum faithful reimplementation

1. Freeze ProofNet#/miniF2F item manifests, gold Lean signatures, Lean 4.19 and a hash-pinned Mathlib image; publish the two corrected gold statements separately.
2. Implement the four methods with identical prompt/model settings and log every candidate, elaborator error, timeout and retry.
3. Reimplement the five-field SAF IR and deterministic translator exactly; reject malformed IR rather than adding undocumented recovery.
4. Run Opus and GTED on a disjoint calibration set, then report TS/SO/TO/BF, per-item transitions and judge disagreement on held-out data.
5. Add expert Lean annotations for semantic equivalence and compare compiler-only, GTED, Opus and proofability signals at equal token/elaborator budgets.

Difficulty: **very high** for numeric reproduction; the matrix analysis can be recreated only after reconstructing unavailable item-level artifacts.
