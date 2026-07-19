# P0038 Asset audit

The arXiv v1 PDF was processed with the installed `read-paper` skill; the key figures and result table were visually inspected on 2026-07-16. Fresh extraction identified Figure 1 as high confidence; Figure 2's pseudocode crop was low confidence, so the full-page render of PDF p.4 was used for verification.

| Asset | PDF location | What was verified |
|---|---|---|
| `../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0038-openprover/figure-1-openprover-loop.png` | Figure 1, p.2 | Planner, Whiteboard, Repository, Workers, Verifiers and Lean tools loop. |
| `../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0038-openprover/figure-2-pseudocode.png` | Algorithms 1-2, p.4 | Budget-bounded PlannerStep and parallel action execution. Crop was cross-checked with full page. |
| `../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0038-openprover/table-2-proofnet-results-p005.png` | Table 2, p.5 | 185-theorem ProofNet results: 36.8/57.3 and 21.1/28.1. |

Full-page renders of pp.2, 4 and 5 were retained only in the skill temporary workspace; no PDF/intermediate file was copied into the vault.
