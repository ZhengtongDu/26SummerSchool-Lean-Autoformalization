# P0011 Reproduction audit

## Paper-reported contract

- Apply 60 deterministic, named, guarded paraphrase rules while masking mathematical spans.
- Evaluate baseline/perturbed pairs from ProofNet# (185) and miniF2F (244) with four frontier and three 7B open-weight autoformalizers.
- Compile every Lean output; count non-compiling predictions as non-equivalent.
- Use BEq+ bidirectional proof search as the primary equivalence test and GTED as a structural cross-check.
- Run open-weight models at temperature 0; use 2,048 maximum output tokens and model-recommended prompt formats.
- Report 95% bootstrap intervals and per-rule/category/error breakdowns.

## Artifact verification

- **Paper code URL:** <https://anonymous.4open.science/r/F232/>
- **Access date:** 2026-07-16
- **Observed result:** HTTP 401 on the repository page; guessed API/README endpoints returned 404.
- **Verified revision/license:** unknown.
- **Accessible artifact:** arXiv v2 PDF and its embedded appendices only.

## Missing settings

- Exact rule files, theorem-rule pair manifest, generated outputs, and bootstrap script.
- Lean release, Mathlib commit, BEq+ and GTED revisions/timeouts.
- Full frontier-model prompts, API snapshots, request parameters, and token accounting.
- Open-weight checkpoint hashes, quantization, serving hardware, and seed.
- BEq+ wrapper patch implementation and raw proof-search outcomes.
- Expert audit confirming every triggered rewrite preserves meaning in context.

## Minimal faithful rerun

1. Reconstruct a versioned rule manifest with pattern, replacement, guards, mathematical-span masking, citation, and unit tests.
2. Pin exact ProofNet#/miniF2F item hashes and one Lean/Mathlib container.
3. Freeze model/checkpoint/API revisions, prompts, temperature 0, output cap, and retry policy.
4. Save every baseline/perturbed input and raw output, compile result/error, BEq+ result/trace, and GTED score.
5. Recompute pair counts, surface consistency, compile-both, error taxonomy, and bootstrap intervals.
6. Have Lean/math experts adjudicate a stratified sample of rule validity and BEq+ failures before semantic claims.

## Reproduction risk

**High:** the experimental idea is straightforward, but the inaccessible release and unpinned formal/model environments prevent exact replay.

