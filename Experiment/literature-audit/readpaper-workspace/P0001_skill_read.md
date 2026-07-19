---
paper_id: P0001
title: "LeanDojo: Theorem Proving with Retrieval-Augmented Language Models"
arxiv: "2306.15626v2"
read_with: "read-paper"
date_read: "2026-07-16"
pdf_sha256: "8eb0b3e351150d330202e30af528c9eb548a79905f52bdb0db04686a75b02649"
---

# LeanDojo

## Skill workflow evidence

- Ran `prepare_read_paper_workspace.py --slug p0001-leandojo --readpaper-dir Experiment/literature-audit/readpaper-workspace`.
- Downloaded the arXiv PDF to the skill-provided `pdf_file`; ran `pdftotext` to the skill-provided `text_file`.
- Ran `extract_pdf_assets.py` for pages 2, 8, 9, and 24. The manifest reports 40 PDF pages, 3 Figure crops, 18 embedded images, and 4 full-page renders.
- Visually inspected Figure 1 (pipeline/proof tree) and full page 9 (Tables 1-2); copied the verified result render under `attachments/read-paper-p0001-leandojo/verified/`.

## Reading summary

LeanDojo exposes elaborator provenance, accessible premises, tactic state transitions, and reliable `initialize`/`run_tac` interaction. ReProver uses a ByT5-small DPR retriever, accessible-premise masking, and in-file hard negatives before tactic generation and best-first search. On the Lean 3 benchmark it reaches 51.2% Pass@1 on the random split and 26.3% on the novel-premises split; retrieval-only R@10 is 38.4% and 27.6%. The key project lesson is to preserve premise accessibility and environment version in any retrieval/router evaluation, while treating theorem-level proof success as distinct from semantic faithfulness.

Full 34-field decision analysis: [P0001 analysis](../../../Context/research/literature/paper-capsules/P0001/analysis.md).

