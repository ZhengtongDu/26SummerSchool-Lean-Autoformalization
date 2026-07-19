# P0010 Reproduction Audit

## Frozen sources

- Paper: arXiv:2410.10135v1, downloaded and read as PDF on 2026-07-16.
- Repository: `https://github.com/rookie-joe/FormalAlign`, commit `8de2b4385cc46480d26e7af66e00cafa2d406746`.
- Repository and paper were audited separately; current repository contents are not assumed to be the exact experimental revision.

## What is available

The repository contains FormL4/miniF2F-derived data, annotation material, and `create_misalign.py` with deterministic seeding. This is sufficient to inspect or regenerate part of the synthetic perturbation pipeline.

## What is missing

- FormalAlign training and evaluation code.
- Released Mistral-7B checkpoint or adapter.
- Lean and Mathlib pins.
- Environment lock and executable commands for Tables 3-6.
- Exact split manifest with source hashes and deduplication report.
- A license.

## Conflicts that must be resolved before replay

Appendix C.1 prose reports batch size 512 and learning rate `2e-6`; Table 7 reports global batch size 128 and learning rate `5e-6`. Main-text and appendix descriptions also disagree on the number of generated negatives. A reproduction should run both hyperparameter interpretations and preserve a frozen item-level manifest.

## Minimum faithful reproduction

1. Pin the paper's data files by SHA-256 and construct disjoint train/calibration/test manifests.
2. Pin Lean 4 and Mathlib even if only used for filtering.
3. Reimplement Equations (1)-(5) with Mistral-7B and run the two conflicting hyperparameter settings.
4. Report AS plus calibrated precision/recall/AUROC on natural and synthetic errors separately.
5. Include CE-only, contrastive-only, certainty-only, similarity-only, BLEU, compiler, and matched-cost LLM-judge baselines.
6. Release per-item scores, human labels, prompts, and failures.

## Difficulty and verdict

Difficulty: **high**. Result tables are not independently reproducible from the public repository. The corruption data remain usable as a benchmark slice, but the paper's learned evaluator should be treated as an unreplicated baseline.

