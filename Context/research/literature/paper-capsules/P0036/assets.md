# P0036 Asset audit

The arXiv v1 PDF was already downloaded and processed in the skill workspace on 2026-07-16. The `read-paper` asset extractor generated a manifest at `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0036-signal-coverage/images/manifest.json`; the PDF was also rendered with `pdftotext -layout` and selected pages were visually inspected. Long-term copies below are the only assets referenced in this note.

| Asset | PDF location | What was verified |
|---|---|---|
| `../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0036-signal-coverage/figures/figure-1-p002.png` | Figure 1, p.2 | 2x2 elaborator-pass/fail by semantic-equivalence matrix; definitions of TS, SO, TO, BF, TC% and SF%. |
| `../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0036-signal-coverage/figures/figure-2-p004.png` | Figure 2, p.4 | Vanilla DeepSeek V4-Pro x ProofNet# cell counts and Opus/ elaborator disagreement. |
| `../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0036-signal-coverage/figures/figure-4-p005.png` | Figure 4, p.5 | Per-problem Vanilla -> Lean-Retry transition matrix, including TO rescue and newly created SO. |
| `../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0036-signal-coverage/figures/figure-6-p008.png` | Figure 5/6, p.8 | Cross-model TC bars and SAF K-saturation curve; source page was used because the crop includes surrounding text. |

Additional full-page renders in the temporary workspace were inspected for pp.1-8, 10-13, including Tables 1, 3-7 and Appendix cases. The extractor marked Figure 1/2/4 and the p.8 Figure 5/6 crop as high-confidence long-term selections; the automatically detected p.7 crops for Figures 5/6 were low-confidence text-region crops and are not referenced. No PDF, intermediate text, embedded fragments or full-page renders were copied into the vault.
