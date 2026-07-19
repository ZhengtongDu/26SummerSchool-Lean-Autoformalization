# P0001 Reproduction audit

## Frozen source

- PDF: arXiv:2306.15626v2, downloaded 2026-07-16 to `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0001-leandojo/paper.pdf`.
- SHA-256: `8eb0b3e351150d330202e30af528c9eb548a79905f52bdb0db04686a75b02649`.
- Extraction workspace was created by `prepare_read_paper_workspace.py`; text and asset manifests remain in the skill temp directory.

## Paper-reported contract

- Lean 3 mathlib commit `19c869...`; Lean 4 appendix commit `3ce43c...`.
- `google/byt5-small`, AdamW, batch 8, warmup 2,000 steps, cosine decay, retriever/generator learning rates `1e-4`/`5e-4`.
- Three negatives per retriever example, one in-file; generator retrieved-premise dropout 0.5; 2,300-token input truncation.
- 100 retrieved premises/state, 64 beam candidates/state, best-first search, ten-minute theorem timeout.

## Available

The paper gives a data schema, exact historical commits, model family, key hyperparameters, split counts, and public LeanDojo/Zenodo locations. This is stronger than most adjacent systems and supports a faithful small-scale replay.

## Missing or risky

- Exact repository commit corresponding to the PDF's released code/model is not named.
- Historical Lean/Lean 4 dependencies may no longer build without containerized toolchains.
- Random seeds, optimizer implementation versions, search tie-breaking, and all preprocessing hashes are not reported.
- GPT-4 baseline contamination is explicitly possible; private baseline systems are not reproducible.
- Main benchmark is Lean 3 while current project work is Lean 4; direct score comparisons are invalid without a port.

## Minimum faithful rerun

1. Pin both historical mathlib commits and record toolchain binaries.
2. Download benchmark files and verify split counts and premise provenance hashes.
3. Reproduce retriever-only R@k first, then generator and best-first search under the ten-minute cap.
4. Report random and novel-premises results separately, including accessible-candidate recall and no-retrieval control.
5. Add a current Lean 4 slice with the same schema and an independent semantic audit; do not mix it with the original numbers.

## Verdict

**Medium difficulty, high baseline value.** The core experiment is replayable with historical environment work; the major residual risks are contamination, version drift, and theorem-level-only evaluation.

