---
paper_id: P0014
title: "Lean Refactor: Multi-Objective Controllable Proof Optimization via Agentic Strategy Search"
arxiv: "2605.20244v1"
read_with: "read-paper"
date_read: "2026-07-16"
pdf_sha256: "9f1874e872fae230dea0bc8397a91cbc64df15308ed7efcb0c8a079f911e4601"
---

# Lean Refactor

## Skill workflow evidence

- Ran `prepare_read_paper_workspace.py --slug p0014-lean-refactor --readpaper-dir Experiment/literature-audit/readpaper-workspace`.
- Downloaded and read the complete 33-page arXiv v1 PDF; verified file type, page count, SHA-256, and ran `pdftotext -layout`.
- Ran `extract_pdf_assets.py` for pp.2, 4, 6-9, 20-22, and 24. Manifest: nine Figure crops, 33 embedded images, and ten full-page renders.
- Visually inspected the framework pipeline (Figure 4), objective-conditioned retrieval (Figure 5), and Table 4/5 compile/version result page; verified copies are retained under `attachments/read-paper-p0014-lean-refactor/verified/`.

## Reading summary

Lean Refactor externalizes proof-optimization knowledge into 9,237 location-grounded strategies distilled from over 200K verified long-short pairs. A Qwen3 retriever supports semantic shortening, compile-cost reranking, and target-version filtering; a frozen LLM planner/refactorer/debugger compiles each edit and replans after success. Gemini 3 Flash yields 88.40%/70.38%/79.27% length reduction on miniF2F/PutnamBench/Putnam2025 and 33.54%-27.69% on four research repositories. Compile-aware reranking reaches 30.17%, 42.62%, and 60.14% relative compile-time reduction, while cosine-only miniF2F is -103.98%. Version filtering helps four of six tested cells and zero-shot miniF2F transfer reaches 166/194 proofs at Mathlib v4.29.0, but research cross-version evaluation is unavailable and the central artifact is not linked in v1.

Full 34-field decision analysis: [P0014 analysis](../../../Context/research/literature/paper-capsules/P0014/analysis.md).
