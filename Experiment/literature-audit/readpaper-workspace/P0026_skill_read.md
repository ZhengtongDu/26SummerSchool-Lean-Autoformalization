---
paper_id: P0026
title: "Premise Selection for a Lean Hammer"
arxiv: "2506.07477v2"
read_with: "read-paper"
date_read: "2026-07-16"
pdf_sha256: "7fab87e7f3d9c6a5152176fe7163c6d5fe78a898a51b4eccbddd6f9f12f949f0"
---

# Premise Selection for a Lean Hammer

## Skill workflow evidence

- Ran `prepare_read_paper_workspace.py --slug p0026-lean-hammer --readpaper-dir Experiment/literature-audit/readpaper-workspace`.
- Downloaded and read the complete 20-page arXiv v2 PDF; verified file type, page count, SHA-256, and ran `pdftotext -layout`.
- Ran `extract_pdf_assets.py` for pp.1, 3, 4, 7-9, 19, and 20. Manifest: five Figure crops, two embedded images, and eight full-page renders.
- Visually inspected the LeanHammer pipeline (Figure 1), proof-rate/runtime analysis (Figure 2), and premise-budget sweep (Figure 3); verified copies are retained under `attachments/read-paper-p0026-lean-hammer/verified/`.

## Reading summary

LeanPremise is a normalized-signature, cosine-retrieval selector trained with whole-proof and implicit-premise labels. LeanHammer combines it with Aesop, Lean-auto, Zipperposition, and Duper, while caching fixed-version and user-local premise embeddings. On a 500-theorem Mathlib test holdout, the 82M selector reaches recall@32 72.7% and the full/cumulative hammer proves 30.1%/33.3%; cumulative model-size and MePo unions reach 37.3%/39.6% against a 43.0% ground-truth ceiling. Translation and symbolic-search failures dominate the remaining gap. The system is a strong P05 retrieval-to-verifier baseline, but is evaluated on one Lean release and a random Mathlib split.

Full 34-field decision analysis: [P0026 analysis](../../../Context/research/literature/paper-capsules/P0026/analysis.md).
