# P0025 - LeanSearch v2: Global Premise Retrieval for Lean 4 Theorem Proving

> Evidence basis: arXiv:2605.13137v2 PDF, downloaded and visually audited on 2026-07-16. PDF SHA-256: `4a32a3d735fe6c52fffd4b3129989fcd3221d9da5a11ddcb094816dae8f7517b`. Repository and service availability are treated separately in `reproduction.md`.

## Personal assessment

This is the strongest direct comparator for P05. The useful distinction is between single-query semantic search and a set-valued, proof-strategy-level retrieval task. The fixed downstream reflection loop is especially valuable because it tests whether retrieval metrics matter to proving rather than stopping at Recall@k. The main unresolved risk is external validity: all experiments are Lean 4/Mathlib and the downstream loop is intentionally much simpler than a repository-scale agent.

## 1. Citation and version

Guoxiong Gao, Jingda Xu, Zeming Sun, Jiedong Jiang, Yutong Wang, Peihao Wu, Bryan Dai, and Bin Dong. *LeanSearch v2: Global Premise Retrieval for Lean 4 Theorem Proving*. arXiv:2605.13137v2 [cs.IR], 14 May 2026.

## 2. Publication status

The inspected document is an arXiv preprint (v2). It does not claim a peer-reviewed venue in the PDF header.

## 3. Problem definition

**Global premise retrieval** asks for the logically coherent set of library lemmas required by an entire theorem proof, rather than a lemma that advances one local proof state. A query can require several lemmas from distant Mathlib modules connected by an abstract proof strategy (the cyclotomic irreducibility example in Figure 1). The output is a ranked set of declarations; reasoning mode additionally constructs a proof sketch and filters candidates.

## 4. Why the problem matters

Mathlib encourages reuse, but theorem statements often share no vocabulary with the most useful lemmas. Local premise selectors can miss intermediate reductions and alternative proof routes, while generic reasoning-retrieval benchmarks score each document independently. Global retrieval measures whether a coherent set can support a complete proof strategy (Introduction and Section 1).

## 5. Inputs and outputs

- **Standard mode:** natural-language query to a ranked list of Mathlib declarations, each carrying kind, name, signature, value (when available), source location, dependencies, and informalized description.
- **Reasoning mode:** informal description plus formal theorem statement; output is filtered per-subquery lists aggregated into a top-k declaration ranking.
- **Prove task:** retriever output is injected into a fixed simple reflection loop; output is a Lean-verified, sorry-free proof or failure.

## 6. Formalization granularity

The benchmark spans individual Mathlib declarations (MathlibQR), theorem-level global proof support (MathlibMPR), and single-theorem proof generation (FATE-H/MathlibMPR-Prop). It is not a repository-level planner and does not alter theorem statements.

## 7. Lean/Mathlib version

The standard corpus is extracted from Mathlib `v4.28.0-rc1`; MathlibQR construction uses `v4.29.1`. The paper also lists v4.29.1 among licensed assets. Exact Lean toolchain and commit for every baseline snapshot are not fully pinned in the paper, although the fair subset controls snapshot availability.

## 8. Dataset construction

MathlibQR contains 200 expert-selected declarations from 25 top-level Mathlib folders and up to six query styles (Lean, LaTeX, natural language, slogan, nickname, special case), yielding 946 rows. MathlibMPR contains 69 nontrivial theorems from merged Mathlib pull requests, with one to eight premise groups (mean 2.96); group members are interchangeable for a proof step and some queries include expert-annotated alternative proof routings. A 50-item `MathlibMPR-Prop` subset has a uniform `:= by sorry` statement format.

## 9. Train/dev/test split

LeanSearch v2 does not task-train its embedder or reranker on Mathlib. MathlibQR reports a fair 810-row/171-declaration intersection of four system snapshots, alongside looser 937-row and 946-row perspectives in Appendix C.4. MathlibMPR is a 69-query evaluation set; FATE-H has 100 problems and MathlibMPR-Prop 50. No conventional train/dev/test split is used for the retrieval model.

## 10. Contamination controls

The selected MathlibMPR pull requests postdate all compared search-engine corpora and are reported as more than six months after the Claude Sonnet 4.5 knowledge cutoff, reducing benchmark leakage. The fair MathlibQR subset controls snapshot reachability. The paper does not provide a full pretraining-data audit for Qwen models or a content-hash deduplication report.

## 11. Method

**Standard mode:** Jixia extracts declarations and a dependency DAG; declarations are informalized bottom-up with dependency descriptions using Qwen3-32B, with Gemini 2.5 Pro fallback. Qwen3-Embedding-8B embeds structured passages; Qwen3-Reranker-8B reranks the top 50 using a kind-aware binary relevance prompt. No task-specific fine-tuning is performed.

**Reasoning mode:** Claude Sonnet 4.5 generates/revises a proof sketch, Kimi K2 Instruct filters each subquery's candidates (including an explicit empty-set outcome), and a feasibility judge accepts or returns structured feedback. Up to three revisions follow the initial sketch. Per-subquery lists are aggregated by rank discount $1/\log_2(i+2)$, discarding incomparable raw scores.

## 12. Agent state, actions, observations and tools

Reasoning mode is a bounded retrieval workflow, not a general coding agent. State consists of the theorem, current sketch, retrieved candidates, filter decisions, and judge feedback. Actions are generate/revise sketch, query standard mode, filter candidates, judge feasibility, and aggregate accepted lists. It does not edit Lean files or inspect compiler traces during the retrieval benchmark.

## 13. Retrieval component

The standard index covers all extractable declarations in Mathlib v4.28.0-rc1. Candidate passages include declaration kind, qualified name, type signature, informal description, and definition/class/instance values. The reranker adds the largest standard-mode gain: on fair-810, nDCG@10 rises from 0.494 retriever-only to 0.623 with reranking; kind-aware prompts add roughly 2-3 points beyond reranking without kind tags.

## 14. Verifier/compiler feedback

The retrieval benchmark's filter/judge feedback is symbolic only at the candidate-contract level; it does not compile candidate premises. In the Prove task, a Lean 4 REPL verifies each prover attempt and the simple reflection loop routes the verifier trace through retrieval before the next attempt. Success requires a Lean-verified proof with no active `sorry`.

## 15. Memory

No persistent memory or cross-query cache is evaluated. The reasoning loop retains only its current sketch, filtered lists, and structured rejection feedback; standard-mode corpus metadata and embeddings are offline index state.

## 16. Search/planning

The sketch generator plans at proof-strategy granularity and emits subqueries rather than Lean code. A judge-driven reviser can reroute a plan when the corpus cannot support a premise. This is bounded test-time planning (initial sketch plus up to three revisions, two parallel branches in the reported instrumentation), not learned long-horizon search.

## 17. Reward or selection signal

Standard retrieval ranks by cosine similarity then reranker $P(yes)$. Reasoning mode selects a sketch by binary feasibility judgment and aggregates accepted declarations by position discount. The Prove task selects a proof by Lean compilation and absence of `sorry`; no training reward is used.

## 18. Baselines

MathlibQR compares LeanExplore, LeanFinder, LeanSearch v2 retriever-only, and full reranked LeanSearch v2. MathlibMPR compares INF-X-Retriever (with ablations), ReasonIR, DIVER (full and component ablations), and proof-state premise selectors ReProver, LeanPremise, and LeanStateSearch. The Prove task compares no retrieval, LeanFinder, LeanStateSearch, INF-X-Retriever, standard mode, and reasoning mode.

## 19. Metrics

MathlibQR uses binary single-document nDCG@1/5/10, Recall@10/50/100, and a blinded Claude Sonnet 4.5 mean-rank judge over 2,430 judgments/system. MathlibMPR uses group Recall@k (an interchangeable lemma hits a group) and Covered@k (all groups of an original or alternative routing hit). Prove reports solved count/percentage within eight reflection rounds.

## 20. Main quantitative results

Table 1 (fair-810): full LeanSearch v2 reaches nDCG@1/5/10 `0.470/0.601/0.623`, Recall@10/50/100 `0.780/0.847/0.858`, and judge mean rank `1.63`; LeanFinder is `0.370/0.514/0.533`, `0.698/0.824/0.875`, rank `2.87`. Table 2: reasoning mode group Recall@10 `46.1%` and Covered@10 `30.4%`, versus DIVER full `38.0%`/`24.6%`; premise-selection LeanStateSearch reaches `9.3%` group Recall@10. Table 3 fixed-loop proving: FATE-H reasoning mode solves 20/100 (20.0%) and MathlibMPR-Prop 7/50 (14.0%), versus best non-v2 16/100 and 5/50, and no retrieval 4/100 and 2/50.

![Reasoning mode pipeline](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0025-leansearch-v2/figures/figure-4-p005.png)

![Fixed-loop prove results](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0025-leansearch-v2/verified/prove-p009-verified-20260716.png)

## 21. Ablations

On MathlibQR, reranking contributes about +0.101 nDCG@5 (0.472 to 0.572) and kind-aware prompting another +0.029 (to 0.601). On FATE-H, replacing Sonnet with Kimi in the prover preserves ordering but lowers success from 4/14/20 to 1/8/12 for no retrieval/standard/reasoning. Bypassing reasoning-mode reflection (zero revisions) lowers FATE-H success from 20 to 16. These are useful causal checks, though the loop and API budgets remain narrow.

## 22. Cost and compute

Embedding the Mathlib corpus reportedly takes about six hours on one accelerator; the standard service uses two accelerators and returns a query in about 0.2 seconds. A reasoning-mode query costs approximately $1.10 at stated API pricing. The paper reports roughly 3-4 GPU-hours for baseline/ablation runs. The Prove loop uses Claude Sonnet 4.5 as prover/reflection model and eight reflection rounds; exact token caps, temperatures, and hardware for all calls are not specified.

## 23. Failure taxonomy

The paper's main failure mode is uncoverable or incomplete proof sketches: a valid mathematical route may have no usable corpus candidate, which motivates empty-set filtering and rerouting. Query-rewriter drift (INF-X rewriter 17.4% vs bare 28.2% group Recall@10) is another observed failure. The limitations note untested interactions with complex agents and non-Lean libraries; no per-item semantic error taxonomy is supplied.

## 24. Semantic-faithfulness evaluation

No natural-language semantic-faithfulness metric is used. MathlibMPR premise groups and Lean-verified downstream proofs test retrieval/provability, not whether a generated theorem statement matches an external mathematical intent. This leaves the compile-versus-meaning boundary open for P03/P04.

## 25. Code/data availability

The paper links code/data/benchmarks at `https://github.com/frenzymath/LeanSearch-v2`, standard-mode API `https://leansearch.net/`, and Jixia. It states that all code, data, and benchmarks are open-sourced. The exact experiment commit, index snapshot, and model-call logs are not named in the PDF.

## 26. Reproduction difficulty

Medium-high. The method and key prompts/metrics are described well, and Appendix B-D expose many protocols, but reproducing the full Mathlib corpus requires large LLM informalization and embedding/reranking compute, historical Mathlib snapshots, hosted APIs, and proprietary model versions. Downstream proof numbers are especially sensitive to prover/reflection prompts and budgets.

## 27. Strongest contribution

The paper isolates a meaningful retrieval object (a set of premise groups) and demonstrates metric-to-proof transfer under a fixed loop. The rank-only cross-subquery aggregation and explicit empty-set signal are practical design choices for routing.

## 28. Strongest limitation

The downstream evidence is intentionally a minimal single-theorem reflection loop; it does not establish that global retrieval remains useful when a strong coding agent can reformulate queries, prove local lemmas, or navigate repositories. The corpus is Mathlib-only and the full index is expensive to rebuild.

## 29. Claims not supported by experiments

- “First” reasoning-retrieval application to Lean is a priority claim, not an exhaustive historical proof.
- The method's language-agnostic design is not supported by Coq/Isabelle experiments.
- Retrieval ordering may not transfer to repository-scale formalization or adaptive agents beyond the fixed loop.
- Open-sourcing is stated, but an independently frozen index, prompts, and exact service revision are not demonstrated in the PDF.

## 30. Direct implication for my project

P05 must compare local/step-level, global/sketch-level, and verifier-aware routing under a fixed prover, with cost and candidate-set metrics. The two key reusable contracts are (i) group-level ground truth with alternative routes and (ii) a downstream loop that varies only the retriever. A new contribution needs either adaptive query/stop policy or lower cost at matched success, not another reranker-only result.

## 31. Possible reusable implementation

Reuse MathlibQR's query-style slices, MathlibMPR group/route annotation, rank-discount aggregation, empty-set filter, and reflection-round ablation. Add proof-state/error-conditioned query logging, exact index hashes, per-query token/cost accounting, and a repository-scale held-out benchmark.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | low | No proof repair patch representation. |
| P02 Sketch2Lean-IR | medium | Sketch decomposition is adjacent, but target is premise retrieval rather than typed IR. |
| P03 LeanSpec-Critic | low | No semantic alignment critic. |
| P04 ProvableForm | medium | Downstream proofability is measured, but candidate statement selection is not. |
| P05 AdaRetrieve | **critical** | Direct SOTA global-premise retrieval comparator. |
| P06 PatchMem | low | No persistent verified memory. |
| P07 DynAlignBench | medium | Strong benchmark protocol but no semantic drift labels. |
| P08 LemmaMiner | medium | Group annotations can seed missing-lemma mining. |
| P09 RepoCoherence | low | No repository coherence task. |
| P10 AgentEvalLean | medium-high | Fixed reflection loop is a useful minimal retrieval baseline. |

## 33. One experiment this paper makes necessary

Hold the prover model, reflection rounds, token budget, and compiler-call cap fixed; compare no retrieval, LeanDojo-style local retrieval, LeanSearch v2 standard/reasoning, and an adaptive error-conditioned router on a time-split repository benchmark. Report group recall, proof success, retrieval calls, tokens, dollars, and success-cost curves. Include a zero-revision control to separate sketch quality from reflection budget.

## 34. Questions or contradictions requiring cross-paper checking

1. Does global premise retrieval retain its 20% FATE-H gain when a general coding agent can call retrieval repeatedly or prove missing lemmas locally?
2. How much of the group-recall gain comes from alternative proof-routing credit versus the original PR route?
3. Can TheoremGraph graph expansion improve LeanSearch's set coverage without inflating candidate count and cost?
4. Does DRIFT-style decomposition help when the query is a formal proof state rather than an informal theorem statement?
5. What is the retrieval/prover interaction under current Mathlib versions and a fully pinned open index?

