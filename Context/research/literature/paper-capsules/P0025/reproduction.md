# P0025 Reproduction audit

## Frozen source

- PDF: arXiv:2605.13137v2, downloaded 2026-07-16 to `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0025-leansearch-v2/paper.pdf`.
- SHA-256: `4a32a3d735fe6c52fffd4b3129989fcd3221d9da5a11ddcb094816dae8f7517b`.
- Skill workspace and extraction manifest are in `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0025-assets/`.

## Paper-reported contract

- Standard corpus: Mathlib v4.28.0-rc1; MathlibQR construction v4.29.1.
- Qwen3-32B hierarchy informalization, Qwen3-Embedding-8B, Qwen3-Reranker-8B; no task-specific fine-tuning.
- Reasoning mode: Claude Sonnet 4.5 sketch/judge/reviser, Kimi K2 Instruct filter, initial sketch plus up to three revisions, rank-only cross-query aggregation.
- Prove task: Claude Sonnet 4.5 prover/reflection, eight rounds, FATE-H 100 and MathlibMPR-Prop 50, Lean-verified sorry-free success.

## Available

The PDF specifies benchmark curation, fair snapshot intersection, query contracts, judge randomization, group metrics, ablations, and code/API URLs. Appendix B-D provide enough detail to implement a compatible evaluator without copying the hosted service.

## Missing or risky

- Exact Git commit/index snapshot and full corpus dumps are not identified in the PDF.
- Closed-model versions, prompts, decoding/token caps, and API pricing snapshots are not fully frozen.
- The reasoning loop's two-branch instrumentation and the Prove loop's compiler timeout/seed details require author artifacts.
- MathlibMPR annotations are expert-curated and alternative-routing credit can affect absolute Covered scores.
- The minimal downstream loop may understate or overstate value inside a full coding agent.

## Minimum faithful rerun

1. Freeze Mathlib commits, declaration metadata, benchmark JSON, premise groups, and all query/route hashes.
2. Rebuild standard mode and verify Table 1 before adding reasoning mode.
3. Reimplement group Recall/Covered with both main-only and main-or-alternative routing.
4. Run the fixed Prove loop with identical model, token, reflection, and compiler budgets across retrievers.
5. Log every sketch, filter decision, empty-set result, revision, retrieved ID, compiler trace, token, and dollar cost.

## Verdict

**Medium-high difficulty.** Retrieval contracts are clear, but exact numbers depend on large historical indices and proprietary inference services. It is an excellent protocol baseline and a risky black-box artifact.

