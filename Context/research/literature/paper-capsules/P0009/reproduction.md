# P0009 Reproduction audit

Access date: 2026-07-16.

## Frozen paper and repository

- Paper: arXiv:2406.01940v2, PDF SHA-256 `1cfc906589df5afc7de61141cfd3e3ad5d4cdda659b60c41111a3b84bc0bdf10`.
- Repository: `https://github.com/rookie-joe/PDA`, audited at `7f65d2c27e79239d754e08af2de84a4cea58acc7` (tree `c70aa0ceb752cf79612d287305ec16f3d9263cc8`).
- Paper and repository snapshots are kept separate because README result tables differ from PDF v2.

## Available pieces

- FormL4 train/random/basic/real JSON files and raw extraction archive.
- Gemini/OpenAI informalization scripts and preprocessing.
- Human annotation protocols and labels.
- Paper library revisions, training hyperparameters, prompt templates and generation settings.

## Missing or ambiguous pieces

- Exact Lean release/toolchain corresponding to Table 11.
- Autoformalizer/verifier training and evaluation implementation; repository folders are placeholders or point elsewhere.
- Released checkpoints and model revisions.
- Exact item-level split manifest and semantic deduplication report.
- Random seeds for training and complete API model snapshots.
- A single authoritative result snapshot: repository README and PDF v2 disagree.

## Minimum faithful replay

1. Freeze all four FormL4 files with hashes and validate their row counts and theorem identities.
2. Reconstruct the Table 11 Lean/Mathlib environment and record the exact `lean-toolchain`.
3. Implement statement+proof prompts, OSV first-outcome labels and PSV first-error labels from Sections 4 and Appendix P.
4. Train the Mistral-v0.3-7B baseline and one verifier under Appendix I settings.
5. Reproduce greedy and $n=20$ pass@$k$ protocols; log every raw output and compiler trace.
6. Re-run the 60-example semantic audit on a disjoint sample and add natural generator errors.

Difficulty: **high**. Dataset-level analysis is feasible; Tables 4-6 are not independently reproducible from the public repository as audited.
