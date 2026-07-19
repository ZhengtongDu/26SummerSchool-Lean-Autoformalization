# Source Manifest

Generated on 2026-07-16 (Asia/Shanghai).

| Source | Role | Handling |
|---|---|---|
| `/private/tmp/deep-research-report.md` | GPT Pro Deep Research report and embedded starter pack | Read-only source; embedded data blocks are extracted verbatim before audit. |
| `../ReadPaper/` | Existing paper notes and long-term figure assets | Read-only reuse; no existing note or asset is overwritten. |
| `../AAAI-27/` | AAAI project, current results, method boundary, and reusable assets | Read-only audit under its `AGENTS.md`; not modified by this project. |
| `Experiment/literature-audit/readpaper-workspace/` | Fresh per-paper workspaces created by the installed `read-paper` skill | New project-local skill outputs; each must-read has an independent note and temporary workspace mapping. |
| `Context/research/literature/paper-capsules/<paper_id>/` | Decision-oriented 34-field paper analysis | New project-local outputs linked to PDF locations and skill notes. |
| `Experiment/artifact-index/benchmark_matrix_verified.csv` | Separately audited benchmark/version/license matrix | Does not overwrite the handoff snapshot `benchmark_matrix.csv`. |
| `Experiment/literature-audit/reports/DEEP_RESEARCH_VALIDATION.md` | Report-level corrections and evidence boundary | Uses registry IDs; unsupported claims remain explicitly unsupported. |

## Provenance Rules

- The embedded handoff is a starting hypothesis, not verified evidence.
- Paper claims require an inspected PDF location (section/table/figure/equation/appendix).
- Repository, dataset, model, and supplement claims are verified separately and record their own revision or access date.
- Existing `ReadPaper` prose may guide navigation, but is not promoted to evidence without returning to the paper PDF.
- Unknown fields remain `unknown` or `论文未说明`; they are never filled by inference alone.
