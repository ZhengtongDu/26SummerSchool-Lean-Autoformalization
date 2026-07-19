---
paper_id: P0012
title: "TheoremGraph: Bridging Formal and Informal Mathematics"
arxiv: "2606.25363v1"
read_with: "read-paper"
date_read: "2026-07-16"
pdf_sha256: "c3053f07fc0fd2d8137648f0a65fbe02fb3a59e3a1e6e39077893b53e5abc07d"
---

# TheoremGraph

## Skill workflow evidence

- Ran `prepare_read_paper_workspace.py --slug p0012-theoremgraph --readpaper-dir Experiment/literature-audit/readpaper-workspace`.
- Downloaded the complete 31-page PDF, ran `pdftotext`, and searched methods, tables, appendices, licenses, and limitations.
- Ran `extract_pdf_assets.py` for pp.4, 6, 10, and 17. The manifest reports 11 Figure crops, 11 embedded images, and four full-page renders.
- Visually inspected Figure 1 and p.10 Table 6/Figure 5; copied the verified p.10 render under `attachments/read-paper-p0012-theoremgraph/verified/`.

## Reading summary

TheoremGraph builds a statement-level informal graph (11.7M statements/18.3M candidate edges), a typed LeanGraph (388,105 declarations/11.3M edges), and a slogan-embedding bridge. GPT-5.4 affirms 47,952 exact-or-inexact formal/informal matches above cosine 0.8. Name/signature plus search and one-hop graph expansion raise MathlibQR Recall@10 to 0.775, close to LeanSearch v2 reranked 0.780, but transfer to chained premise retrieval drops from 0.224 to 0.165. Treat the graph as provenance-aware candidate memory, not a trusted equivalence DAG.

Full 34-field decision analysis: [P0012 analysis](../../../Context/research/literature/paper-capsules/P0012/analysis.md).

