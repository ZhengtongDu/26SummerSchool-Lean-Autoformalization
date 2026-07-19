---
paper_id: P0037
title: "DRIFT: Decompose, Retrieve, Illustrate, then Formalize Theorems"
arxiv: "2510.10815v4"
read_with: "read-paper"
date_read: "2026-07-16"
pdf_sha256: "cb102b0ce137f8cbc58e78b4fd3d46ff99c97f2c8daf8592f0b207248ab0ebb3"
---

# DRIFT

## Skill workflow evidence

- Ran the skill workspace preparer with slug `p0037-drift` and project-local `readpaper_dir`.
- Downloaded/read the complete 30-page ICLR 2026 PDF and converted it with `pdftotext`.
- Extracted assets for pp.2, 9, 19, and 20. Manifest: three Figure crops, 12 embedded images, four full-page renders.
- Visually inspected Figure 1 and pp.9/20; Figure 3 was marked low-confidence by the extractor and was not promoted as a standalone asset.

## Reading summary

DRIFT breaks an informal theorem into concept-plus-formal-anchor queries, retrieves one dependency per query, and selects up to three illustrative theorems before statement generation. Decomposition nearly doubles ProofNet retrieval F1 (13.77 to up to 27.68) and raises ConNF F1 from 28.17 to 36.88. The strongest ConNF gains require Illustrate: definitions alone can introduce diverse noise. MiniF2F's 0.43 average dependencies expose the opposite regime, where retrieval often distracts. This heterogeneity is direct evidence for a verifier- and budget-aware retrieval gate.

Full 34-field decision analysis: [P0037 analysis](../../../Context/research/literature/paper-capsules/P0037/analysis.md).

