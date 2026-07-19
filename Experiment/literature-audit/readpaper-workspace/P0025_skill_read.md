---
paper_id: P0025
title: "LeanSearch v2: Global Premise Retrieval for Lean 4 Theorem Proving"
arxiv: "2605.13137v2"
read_with: "read-paper"
date_read: "2026-07-16"
pdf_sha256: "4a32a3d735fe6c52fffd4b3129989fcd3221d9da5a11ddcb094816dae8f7517b"
---

# LeanSearch v2

## Skill workflow evidence

- Ran `prepare_read_paper_workspace.py --slug p0025-leansearch-v2 --readpaper-dir Experiment/literature-audit/readpaper-workspace`.
- Downloaded the complete 26-page arXiv PDF; ran `pdftotext` and searched the full text for contributions, examples, metrics, settings, and limitations.
- Ran `extract_pdf_assets.py` for pages 5, 8, and 9. The manifest reports five Figure crops, 12 embedded images, and three full-page renders.
- Visually inspected Figure 4 (reasoning pipeline) and p.9 Table 3 (fixed-loop proof success); the verified full-page render is retained under `attachments/read-paper-p0025-leansearch-v2/verified/`.

## Reading summary

LeanSearch v2 separates standard single-declaration search from global premise retrieval. A hierarchy-informalized Mathlib corpus plus embedding/reranking reaches fair-810 nDCG@10 0.623 and Recall@10 0.780. Reasoning mode decomposes a theorem into subqueries, permits empty filtered sets, and revises the sketch; it reaches group Recall@10 46.1% and Covered@10 30.4% on 69 MathlibMPR theorems. Under a fixed eight-round reflection loop it solves 20/100 FATE-H and 7/50 MathlibMPR-Prop, establishing the batch's strongest retrieval-to-proof transfer evidence.

Full 34-field decision analysis: [P0025 analysis](../../../Context/research/literature/paper-capsules/P0025/analysis.md).
