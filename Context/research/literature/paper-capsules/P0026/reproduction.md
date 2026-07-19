# P0026 Reproduction audit

## Frozen source

- PDF: arXiv:2506.07477v2, downloaded 2026-07-16 to `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0026-lean-hammer/paper.pdf`.
- SHA-256: `7fab87e7f3d9c6a5152176fe7163c6d5fe78a898a51b4eccbddd6f9f12f949f0`.
- Text extraction: `conda run -n dzt pdftotext -layout .../paper.pdf .../paper.txt`.
- Skill extraction workspace: `Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0026-lean-hammer/`.

## Paper-reported contract

- Lean v4.16.0; Mathlib, Batteries, and Lean core premises; 469,965 states and 265,348 filtered premises.
- Random 500-theorem validation and 500-theorem test holdouts; miniCTX-v2-test non-Mathlib splits for transfer.
- LeanPremise small/medium/large (23M/33M/82M), masked InfoNCE, `B=256`, `B-=3`, learning rate `2e-4`, temperature `0.05`.
- LeanHammer full: Aesop plus Lean-auto/Zipperposition/Duper; `k1=16`, `k2=32`; 10s external-prover call, 300s theorem timeout, 200,000 heartbeats.

## Available

The PDF reports extraction rules, normalized signature format, dynamic API/cache behavior, baseline table, proof rates, runtimes, out-of-Mathlib splits, and ablations of data extraction/negative sampling/loss masking. Code, data, model, and tactic repositories are linked.

## Missing or risky

- Exact Mathlib commit, solver versions/configuration, model checkpoints and random seeds are not frozen in the PDF.
- The random-forest baseline uses evaluation data and retrieval errors, so it is an upper bound rather than a clean comparison.
- No confidence intervals or repeated runs; a 500-theorem random split can overrepresent Mathlib idioms.
- External-prover and reconstruction failures are reported in aggregate, without per-theorem trajectories.
- Re-running the large model costs about 6.5 A6000-days; matching local hardware and dependencies may change rates.

## Minimum faithful rerun

1. Pin the five linked repositories, Lean v4.16.0, exact Mathlib/Batteries/core snapshots, Zipperposition, and Duper versions.
2. Recreate the state/premise extractor, blacklist, normalized signatures, whole-proof labels, and 500/500 theorem split from the paper's snapshot.
3. Train all three selectors with fixed seeds and report recall@16/@32 plus theorem-level proof rates for every pipeline variant.
4. Log retrieved premise IDs, translation failures, solver traces, reconstruction failures, heartbeats, wall time, and memory per theorem.
5. Add a time/novel split and miniCTX replay to separate Mathlib memorization from hammer generalization.

## Verdict

**Reproducible in principle but resource-heavy.** The end-to-end contract is unusually concrete and the repositories are public. Exact environment hashes, stochastic controls, and large-model compute are the main barriers to bit-for-bit replay.
