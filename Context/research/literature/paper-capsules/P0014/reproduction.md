# P0014 Reproduction audit

## Frozen source

- PDF: arXiv:2605.20244v1, downloaded 2026-07-16 to `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0014-lean-refactor/paper.pdf`.
- SHA-256: `9f1874e872fae230dea0bc8397a91cbc64df15308ed7efcb0c8a079f911e4601`.
- PDF page count: 33. Text extraction used `conda run -n dzt pdftotext -layout`.
- Skill extraction workspace: `Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0014-lean-refactor/`.

## Paper-reported contract

- Default Lean v4.24.0, Gemini 3 Flash backbone, 30 API calls/theorem, three debug rounds, length threshold 5, and 5/10/20-line chunking.
- Strategy bank: >200K verified long-short pairs, 481,567 raw extractions, 9,237 unique strategies, 639,090 retriever pairs.
- Objectives: semantic top-k for length, compile-cost metadata reranking, version compatibility filtering.
- Benchmarks: miniF2F 194, PutnamBench 75, Putnam2025 66, and 45 each from Analysis/FLT/PFR/PhysLean; PDE/Verina are appendix additions.
- Metrics: syntax-aware token reduction, five-run `lake env lean --profile` for standalone proofs, heartbeats for research repositories, and cross-version type checks.

## Available

The v1 PDF gives strategy schema, decontamination threshold, pair construction, metadata aggregation, agent pseudocode/prompts, benchmark counts, ablations, compile/heartbeat tables, and cross-version tables. Appendix J includes proof-length tokenizer code and Appendix L explains heartbeat measurement.

## Missing or risky

- No Lean Refactor repository, dataset URL, strategy-bank dump, checkpoint, commit hash, or benchmark artifact URL is provided in the inspected PDF.
- Model snapshots, prompts beyond appendices, retrieval top-k/pool size, seeds, token counts, and per-theorem costs are not frozen.
- Building the bank costs about 10,000 GPU-hours and $5,000 API spend; exact hardware scheduling and model-serving versions are unspecified.
- Research projects cannot be recompiled across toolchains, so version evidence is restricted to self-contained PutnamBench/miniF2F.
- Strategy speedup is a joint cluster median and compatibility is an intersection; marginal effects of individual transformations are unknown.

## Minimum faithful rerun

1. Obtain and hash the promised strategy bank/checkpoints, evaluation proofs, prompts, and exact repository commits; otherwise start with a small independently generated bank and label it non-faithful.
2. Pin Lean/Mathlib versions, model/API snapshots, hardware, tokenizer, seeds, and 30-call/3-debug budgets.
3. Reproduce semantic, compile-reranked, random, and no-retrieval variants on all reported benchmark subsets, including five-run profiling and research heartbeat protocol.
4. Log every segment, retrieved strategy/metadata, plan, edit, compiler error, debug round, acceptance decision, token/heartbeat/time cost, and dependency diff.
5. Add held-out repository upgrade commits and per-edit causal profiling to test whether version/cost metadata transfers beyond synthetic long-short pairs.

## Verdict

**Very high reproduction difficulty.** The evaluation contract is well described, but the central bank and checkpoints are not actionable from the v1 PDF, and the data-generation pipeline is expensive and stochastic.
