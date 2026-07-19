# P0035 Reproduction Audit

## Frozen sources

- Paper: arXiv:2606.16541v1, PDF read with `read-paper` on 2026-07-16.
- Official project page audited: `https://pmlrbd.github.io/BPF/` on 2026-07-16.

## Availability result

The page exposes an OpenReview link, but its Code href is `#`; the DriftBench control resolves to a page anchor. No Git repository, archive, environment lock, prompt bundle, or item manifest was found. The paper's phrase “we release” is therefore not reproducible at audit time.

## Environment gaps

Lean 4 and mathlib4 are named but no versions/commits are fixed. The default oracle, tactic timeout, model names, RAG corpus revision, and hardware are incomplete. The supplement is referenced but not linked from the audited page.

## Data integrity gaps

The displayed Table 1 sums to 2,132, while prose says 2,183. Wild split sizes and kappa are given, but source statements, candidate statements, expert labels, and adjudication records are not downloadable.

## Minimum faithful reproduction

1. Release a content-addressed controlled and wild manifest, expert labels, and exact prompts.
2. Pin Lean/Mathlib and implement a deterministic oracle with explicit `yes/no/unknown` outcomes.
3. Reproduce BPF-naive, CPG, APBA, and FGD under fixed probe and candidate budgets.
4. Evaluate on a fresh natural-error test set with calibration isolated from test.
5. Report cost as wall time, compiler calls, tokens, and money, not only relative multipliers.

Verdict: **not directly reproducible**; useful as a conceptual and baseline specification only.

