# P0014 - Lean Refactor: Multi-Objective Controllable Proof Optimization via Agentic Strategy Search

> Evidence basis: arXiv:2605.20244v1 PDF, downloaded and visually audited on 2026-07-16. PDF SHA-256: `9f1874e872fae230dea0bc8397a91cbc64df15308ed7efcb0c8a079f911e4601`. All quantitative claims below are tied to the inspected 33-page v1 preprint.

## Personal assessment

Lean Refactor is directly relevant to P06/P09 because it turns proof transformations into a reusable strategy bank with version and compilation-cost metadata, then filters/reranks the same bank for different objectives. Its strongest result is not raw compression but the demonstration that metadata-aligned retrieval avoids severe objective mismatch: cosine-only shortening can double relative miniF2F compile time, while compile-aware reranking cuts it by 30.17%. The caveats are substantial: strategy construction costs roughly 10,000 GPU-hours plus $5,000 in APIs; cross-version retrieval is tested only on self-contained PutnamBench; filtered retrieval loses in two of six version/model cells; and the PDF promises a release without providing a project URL or frozen artifact.

## 1. Citation and version

Jialin Lu, Soonho Kong, Rodrigo Stehling, Kaiyu Yang, Zhangyang Wang, Weiran Sun, and Wuyang Chen. *Lean Refactor: Multi-Objective Controllable Proof Optimization via Agentic Strategy Search*. arXiv:2605.20244v1 [cs.LO], 18 May 2026. The inspected file is v1.

## 2. Publication status

The PDF is labeled “Preprint” and gives no accepted venue. Results, model/API names, strategy counts, and release claims should therefore be associated with this arXiv v1 rather than a later publication or repository state.

## 3. Problem definition

Given a correct but verbose Lean proof, produce a shorter, cheaper-to-compile, or target-version-compatible proof without changing its theorem statement. A frozen LLM must be steerable at inference time across competing objectives and rapidly changing Lean/Mathlib versions, without retraining for every model, objective, or toolchain release.

## 4. Why the problem matters

Correctness-only prover training creates long, opaque proofs and can favor short but computationally heavy tactics. Lean/Mathlib APIs evolve faster than LLM knowledge cutoffs, while research repositories are deeply pinned to toolchains and dependencies. A reusable transformation memory with measurable execution/version metadata could decouple refactoring knowledge from model weights and reduce repeated fine-tuning.

## 5. Inputs and outputs

- **Input:** theorem statement plus current valid proof, elaborated signature/docstring, invoked dependency signatures, user objective, target toolchain, and retrieved location-grounded strategies.
- **Actions:** segment proof, retrieve/filter/rerank strategies, plan transformations, rewrite a selected span, compile, and debug.
- **Output:** a complete Lean theorem with an unchanged statement and a compiled proof that is shorter than the current candidate. Auxiliary output includes plans, compiler errors, strategy/metadata traces, and success/failure history.

## 6. Formalization granularity

The optimization unit is one theorem proof, with retrieval over 5-, 10-, and 20-line chunks and optional whole-proof transformations. Evaluation covers standalone competition theorems and declarations embedded in multi-file research repositories. It does not perform natural-language autoformalization or theorem-statement synthesis.

## 7. Lean/Mathlib version

Default data collection and experiments use Lean v4.24.0. Strategy compatibility is profiled for non-Mathlib pairs at v4.14.0, v4.16.0, and v4.22.0; zero-shot transfer starts from v4.19.0 and recompiles through Mathlib v4.29.0. Mathlib-derived strategies are excluded from cross-version filtering because Mathlib is tightly coupled to its toolchain.

## 8. Dataset construction

Statements come from NuminaMath-1.5, FineLeanCorpus, Mathlib4, and ATLAS. Goedel-Prover-V2-32B and GPT-OSS-120B sample one to three proof candidates per statement; the longest verified proof is retained. Proofs over 50 tokens are shortened and proofs under 50 are synthetically expanded, yielding over 200K verified long-short pairs. GPT-OSS-120B extracts 481,567 location-grounded raw strategies; an LLM judge filters them and Qwen3-Embedding-8B plus a judge deduplicates them into 9,237 unique strategies. Each strategy stores six semantic fields plus median compile-time reduction and a conservative version-compatibility intersection.

## 9. Train/dev/test split

The strategy retriever is trained on 639,090 `(proof segment, when-to-apply strategy)` pairs. The paper does not report an explicit train/validation split for these pairs, but held-out evaluation statements are filtered upstream. Main evaluation uses miniF2F (194), PutnamBench (75), Putnam2025 B1/B2 theorems (66), and 45 sampled theorems each from Analysis, FLT, PFR, and PhysLean. Appendix M adds PDE (45) and 15 theorems from 14/189 solved Verina tasks.

## 10. Contamination controls

Every candidate training theorem is normalized and exact-matched against the evaluation set. Near duplicates are embedded with Qwen3-Embedding-8B; similarity below 0.8 is accepted, while scores at or above 0.8 are adjudicated by GPT-OSS-120B and confirmed duplicates discarded before proof synthesis. This is stronger than a title-only audit, but it does not cover base-model pretraining contamination or disclose false-positive/false-negative rates of the judge.

## 11. Method

The strategy bank stores title, description, when-to-apply condition, application guide, abstract before/after example, potential length reduction, median compile-cost reduction, and compatible toolchains. A fine-tuned Qwen3-Embedding-8B maps noisy proof chunks to strategies. For length, retrieval uses cosine top-k; for compilation, it retrieves a semantically broad pool then reranks by annotated speedup; for a target version, it filters incompatible strategies. A frozen LLM acts as planner, refactorer, and debugger. Each candidate is compiled; failures receive up to three debug rounds, and only correct length-reducing edits become the new proof.

![Lean Refactor pipeline](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0014-lean-refactor/verified/pipeline-p004-verified-20260716.png)

## 12. Agent state, actions, observations and tools

- **State:** current proof, signature/docstring/dependencies, retrieved strategies with locations/metadata, plan, edit history, API budget, and compiler error.
- **Actions:** segment, embed, retrieve/rerank/filter, propose an ordered plan, rewrite a target region, compile, repair, accept, skip, or terminate.
- **Observations:** Lean compile success/error, proof token length, per-declaration profile/heartbeats, strategy compatibility, and remaining budget.
- **Tools:** Qwen3 retriever, structured strategy index, frozen Gemini/Claude/GPT-OSS agents, Lean compiler/server, `lake env lean --profile`, dependency extractors, and Lean MCP in the Claude Code comparison.

## 13. Retrieval component

The retriever is Qwen3-Embedding-8B fine-tuned for one epoch with in-batch contrastive negatives, boundary jitter, and a margin-based false-negative mask. Training uses per-device batch 16, gradient accumulation 2, four NVIDIA 6000 Ada GPUs, AdamW at `6e-6`, 300 warmup steps, cosine decay, temperature `0.01`, and margin `0.1`. At inference it queries multiple chunk sizes. The numeric top-k/broad-pool size is not disclosed; therefore latency, index size, and sensitivity to retrieval depth cannot be reconstructed from v1.

## 14. Verifier/compiler feedback

Lean compilation is a hard gate. After each refactor, the server compiles the complete theorem; an error is passed to the debugger for up to `D=3` localized repairs. The candidate is accepted only if it both compiles and reduces syntax-aware proof length. Compilation-time experiments run `lake env lean --profile`, exclude import time, and average five compilations; research projects use deterministic `#count_heartbeats` with asynchronous elaboration disabled.

## 15. Memory

The 9,237-strategy bank is reusable cross-task memory. Each canonical strategy aggregates multiple proof pairs, carries the median joint speedup of its cluster, and includes only toolchains supported by every eligible instantiation. The agent also retains within-theorem execution/plan history. There is no online update/replay experiment showing that newly verified patches improve later tasks, and no marginal attribution identifies which strategy in a multi-edit pair caused a speedup.

## 16. Search/planning

The planner sees the current proof, retrieved location-grounded strategies, and history, then outputs ordered JSON steps. The refactorer executes one step; a successful edit triggers dynamic replanning. Failed plans are logged and skipped. The loop stops after 30 API calls (`B=30`), at length threshold 5 (`T=5`), or when no plan is viable. Unlike ProofOptimizer's large candidate sampling, this is sequential verifier-guided agent search.

## 17. Reward or selection signal

Retriever training uses cosine contrastive loss with margin masking. At inference, objective metadata shapes retrieval: semantic similarity for length, annotated median speedup for compile cost, and compatibility membership for a target version. The hard selection rule is compilation plus strictly lower token length; compilation-aware experiments change retrieval ordering rather than the acceptance criterion, so the system does not jointly optimize a scalar Pareto reward.

## 18. Baselines

ProofOptimizer is compared on miniF2F and PutnamBench using its released optimized proofs (8 iterations, `6x64 + 2x1024` samples), but closed checkpoints prevent matched-backbone/budget evaluation elsewhere. Internal controls are Base Agent, Base Agent without retrieval, Lean Refactor without retrieval, and Lean Refactor with random retrieval. A matched-dollar/backbone comparison uses Claude Code + Haiku 4.5 with Lean MCP, Lean skills, and optionally the strategy retrieval tool on PutnamBench/Analysis.

## 19. Metrics

Primary metrics are average relative syntax-aware proof-token reduction, average relative/absolute compile-time reduction, deterministic heartbeat reduction, and number of proofs surviving later Mathlib releases. Dependency-count changes are secondary. Competition proofs are compiled five times on identical hardware; research declarations use heartbeats because wall-clock attribution inside multi-file repositories is unstable. No confidence intervals over agent sampling or repeated end-to-end seeds are reported.

## 20. Main quantitative results

With Gemini 3 Flash, Lean Refactor reduces proof length by `88.40%` on miniF2F, `70.38%` on PutnamBench, and `79.27%` on Putnam2025; ProofOptimizer gives `87.90%/57.20%` on the first two. Research reductions are Analysis `33.54%`, FLT `23.55%`, PFR `20.37%`, PhysLean `27.69%`. With Haiku 4.5, full Lean Refactor achieves `51.35%/21.09%` on PutnamBench/Analysis versus Claude Code's strongest tool configuration `34.91%/10.05%`. Appendix M reports PDE `35.34%` and Verina `53.50%`, but Verina covers only the 14/189 tasks solved upstream.

## 21. Ablations

Planning and targeted retrieval are complementary. On PutnamBench, full `70.38%` exceeds no-retrieval `62.03%`, random retrieval `59.41%`, Base Agent `41.15%`, and Base Agent without retrieval `37.02%`. On Analysis the corresponding values are `33.54/26.54/24.46/17.22/12.10`. Claude Code also improves when given the strategy tool (`33.71 -> 34.91` PutnamBench; `7.86 -> 10.05` Analysis). These ablations share a backbone internally, but the ProofOptimizer comparison does not.

## 22. Cost and compute

The authors estimate roughly 10,000 NVIDIA 6000 Ada GPU-hours, dominated by proof synthesis, strategy distillation, and deduplication, plus approximately USD 5,000 for GPT-OSS-120B/OpenRouter, Gemini 3 Flash, and Claude Haiku 4.5 APIs. Agent runs use Intel Xeon w9-3495X CPUs/6000 Ada GPUs and 30 calls per theorem. The paper does not give total token usage, per-benchmark dollars, wall-clock duration, retriever latency, or variance across deployments.

## 23. Failure taxonomy

No per-attempt error table is reported. Observable failures include planner stalls on long proofs, compiler errors that survive three repairs, no viable length-reducing plan, compile-cost outliers from heavy tactics, and strategy incompatibility under a target toolchain. Cosine-only miniF2F retrieval yields `-103.98%` mean relative compile-time reduction despite a positive absolute decrease, showing severe outliers. Version filtering also loses at v4.14.0, where the compatible pool is small.

## 24. Semantic-faithfulness evaluation

The theorem statement is explicitly held fixed and the Lean compiler verifies every accepted proof, so proof correctness is strong for a formal refactoring task. Verina candidates additionally use integrity checks and allow only `propext`, `Classical.choice`, and `Quot.sound`. The paper does not measure human readability, preservation of intended tactic style, maintainers' acceptance, or whether shortened dependency structure remains pedagogically faithful.

## 25. Code/data availability

The paper says it releases the largest Lean refactoring dataset and includes tokenizer code in Appendix J, but the inspected PDF does not provide a Lean Refactor repository, dataset URL, DOI, artifact hash, or checkpoint link. It links external Lean MCP/skills and source benchmark repositories. Until a concrete artifact is located and pinned, the claimed release is not independently actionable from the PDF alone.

## 26. Reproduction difficulty

Very high. Rebuilding the bank needs multiple large prover/LLM passes, compilation across four toolchains, an LLM judge, Qwen training, approximately 10,000 GPU-hours, and paid APIs. Exact prompts are partly included, but model snapshots, top-k, seeds, data artifacts, index, benchmark samples, and repository commit are not frozen. A smaller inference-only rerun is possible only if the promised bank/checkpoints are obtained.

## 27. Strongest contribution

The paper operationalizes multi-objective proof refactoring as metadata-aware retrieval over reusable verified transformations. The same bank can be semantically retrieved, compile-cost reranked, and version filtered without changing LLM weights. This is a concrete design for patch memory whose validity and cost envelope live outside the model.

## 28. Strongest limitation

Version robustness is demonstrated only on self-contained competition proofs, because research repositories cannot move across toolchains. Metadata is aggregated from the joint effect of all edits in a pair, not causally attributed to an individual strategy. Combined with huge construction cost and an unfrozen artifact, this limits both reproducibility and the claim that the bank will remain maintainable as versions change.

## 29. Claims not supported by experiments

- “Version-robust” is conditional: filtered retrieval is best in four of six cells, but loses for both backbones at v4.14.0.
- “LLM-agnostic” is shown for Gemini 3 Flash, Haiku 4.5, and GPT-OSS-20B in selected settings, not arbitrary frozen models.
- Dependency reduction suggests simplification, but is not a human readability/maintainability study.
- Compile metadata is cluster-joint and cannot prove that the retrieved canonical strategy caused the measured speedup.
- Putnam/miniF2F zero-shot transfer is corpus-dependent: on PutnamBench originals outlive both optimized systems.
- The “largest dataset” and release claim cannot be audited from a URL or hash in v1.

## 30. Direct implication for my project

P06 should store verified patch/strategy records with source/target version intervals, objective measurements, preconditions, and compiler evidence, then test replay rather than assume metadata transfer. P09 must evaluate version robustness on repository commits/toolchain migrations, not only standalone proofs. P05 should use objective signals to filter/rerank retrieval and report the cost of wrong routing, especially token-short but compile-heavy strategies.

## 31. Possible reusable implementation

Reuse the eight-field strategy schema, location grounding, exact/embedding decontamination, conservative compatibility intersection, median cost aggregation, chunked retrieval, metadata composition, planner/refactorer/debugger loop, and hard compile gate. Add per-edit marginal profiling, patch hashes, source/target commits, online insertion/replay, a Pareto acceptance rule, explicit top-k/latency logging, and repository migration tests.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | medium-high | Compiler-guided localized repair exists, but patches are selected for refactoring rather than error-boundary repair. |
| P02 Sketch2Lean-IR | low-medium | Plans are structured JSON but not a typed proof IR. |
| P03 LeanSpec-Critic | low | Statement is frozen and kernel-checked; no independent semantic critic. |
| P04 ProvableForm | low-medium | Objectives rank transformations, not statement candidates. |
| P05 AdaRetrieve | **high** | Direct objective-conditioned filtering/reranking baseline with harmful-routing evidence. |
| P06 PatchMem | **high** | A reusable version/cost-annotated transformation bank is a direct novelty threat. |
| P07 DynAlignBench | medium-high | Multi-objective metadata and runtime trade-offs overlap dynamic alignment, but no benchmark labels/online adaptation. |
| P08 LemmaMiner | medium | Strategies can replace proof blocks with lemmas, but are distilled from successful pairs, not repeated failures. |
| P09 RepoCoherence | **high adjacency** | Research-repository refactoring and version constraints overlap, though cross-version repo migration is absent. |
| P10 AgentEvalLean | high | Planner/refactorer/debugger and matched Claude Code comparison form a strong agent baseline. |

## 33. One experiment this paper makes necessary

Build a frozen multi-version patch-memory benchmark from repository commits. For each verified edit, store exact source/target code, preconditions, source/target Lean/Mathlib commits, length, heartbeats, wall time, and dependency delta. Compare semantic-only retrieval, version filtering, cost reranking, joint filtering+routing, and an online replay memory under matched LLM/compiler budgets. Evaluate both same-version refactoring and real repository upgrades, with per-patch causal profiling and a Pareto gate that prevents length gains from worsening compilation cost.

## 34. Questions or contradictions requiring cross-paper checking

1. Can P06's patch memory retain P0014's version/cost benefits when patches are replayed on genuinely new repositories rather than LLM-generated long-short pairs?
2. How does version-filtered strategy retrieval compare with DRIFT/TheoremGraph dependency-aware retrieval when APIs are renamed rather than merely absent?
3. Why does filtered retrieval fail for both v4.14.0 backbones, and can compatibility coverage/uncertainty predict when filtering should be disabled?
4. Do the 9,237 strategies remain stable after per-edit causal attribution, or are many cluster metadata values artifacts of co-occurring transformations?
5. Is the apparent “seven benchmark” main setup consistent with the PDF's earlier inclusion of PDE and Verina, which are ultimately reported only in Appendix M?
6. Can repository-scale version robustness be measured using real upgrade commits or dependency-isolated declarations, addressing the paper's stated benchmark gap?
