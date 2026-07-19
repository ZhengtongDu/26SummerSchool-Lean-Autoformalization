---
paper_id: P0027
title: "Combining Textual and Structural Information for Premise Selection in Lean"
arxiv: "2510.23637v2"
read_with: "read-paper"
date_read: "2026-07-16"
pdf_sha256: "f9fb8649762fb15d7ce924c0bd4ebcd7c5d217d912d98df3d6bc53fe81be4fbc"
---

# Combining Textual and Structural Information for Premise Selection in Lean

## Skill workflow evidence

- Ran `prepare_read_paper_workspace.py --slug p0027-textual-structural-premise --readpaper-dir Experiment/literature-audit/readpaper-workspace`.
- Downloaded and read the complete 8-page arXiv v2 PDF; verified file type, page count, SHA-256, and ran `pdftotext -layout`.
- Ran `extract_pdf_assets.py` for pp.1-5, 7, and 8. Manifest: three Figure crops, no embedded bitmaps, and seven full-page renders.
- Visually inspected the graph extraction example (Figure 1) and the method/results page; verified copies are retained under `attachments/read-paper-p0027-textual-structural-premise/verified/`.

## Reading summary

P0027 augments ReProver's ByT5 premise/state embeddings with a typed Lean dependency graph and a two-layer RGCN. On the LeanDojo random test split, the six-model model improves R@1/R@10/MRR from 13.42/39.60/0.3283 to 17.98/50.04/0.4095, with EMA reaching 18.31/50.33/0.4140. However, context- and premise-graph ablations can match or exceed the full graph under the no-ensemble control, so the paper does not isolate structural causality and reports no downstream proof rate.

Full 34-field decision analysis: [P0027 analysis](../../../Context/research/literature/paper-capsules/P0027/analysis.md).
