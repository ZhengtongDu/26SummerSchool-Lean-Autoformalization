---
paper_id: P0022
title: "Numina-Lean-Agent: An Open and General Agentic Reasoning System for Formal Mathematics"
arxiv: "2601.14027v1"
read_with: "read-paper"
date_read: "2026-07-16"
pdf_sha256: "0ad6b600dd7f0c53753215103df43582aa012e2b93ae05e82dd4ce9a60e4899d"
---

# Numina-Lean-Agent

## Skill workflow evidence

- Ran `prepare_read_paper_workspace.py --slug p0022-numina-lean-agent --readpaper-dir Experiment/literature-audit/readpaper-workspace`.
- Downloaded/read the complete 8-page arXiv v1 PDF and ran `pdftotext` over the full file.
- Ran `extract_pdf_assets.py` for pp.2, 5, 6, and 8. Manifest: one Figure crop, 11 embedded images, four full-page renders.
- Visually inspected the fresh Figure 1 crop and p.5 result/Blueprint page; both are retained under a `verified/` subdirectory to preserve earlier assets.

## Reading summary

Numina-Lean-Agent delegates formal math engineering to a general coding agent with MCP tools. Lean-LSP-MCP supplies kernel-grounded interaction; LeanDex, Loogle, and local search provide retrieval; Informal Prover and Discussion Partner supply higher-level planning; subagents and recursive Blueprints manage context and long-horizon dependencies. In the v1 evaluation it solves Putnam 2025 12/12 under sequential, no-web conditions, but A5 costs ~2040 minutes/~$1000 and no repeated or matched-budget component study is reported. The system is therefore a strong architecture baseline, not a causal proof of each tool's value.

Full 34-field decision analysis: [P0022 analysis](../../../Context/research/literature/paper-capsules/P0022/analysis.md).

