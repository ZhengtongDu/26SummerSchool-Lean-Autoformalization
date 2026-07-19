# P0016 - SorryDB

> Evidence boundary: paper claims below come from arXiv:2603.02668v2, 24 pages, SHA-256 `d18745bf10c55a5c260cceea3027c749eb576793e97ed343b87d32db91811500`, downloaded, text-extracted, and visually audited on 2026-07-16. Repository observations are a separate audit at `83bd1976b2c0891dfd6dc997cd61956df7005a7f`.

## 1. Citation and version

Austin Letson, Leopoldo Sarra, Auguste Poiroux, Oliver Dressler, Paul Lezeau, Dhyan Aranha, Frederick Pu, Aaron Hill, Miguel Corredera Hidalgo, Julian Berman, George Tsoukalas, and Lenny Taelman. *SorryDB: Can AI Provers Complete Real-World Lean Theorems?* arXiv:2603.02668v2 [cs.AI], 15 June 2026; first posted 3 March 2026.

## 2. Publication status

Accepted at ICML 2026, PMLR 306. The PDF footer and proceedings citation agree.

## 3. Problem definition

Given one `sorry` at a pinned repository/branch/commit/file/position, generate replacement Lean code that discharges exactly that proof obligation in the original project. The target may be a whole theorem or an intermediate hole in a partially written proof (Section 3.1).

## 4. Why the problem matters

Competition benchmarks omit the local APIs, version differences, dependency chains, and incomplete proof sketches encountered by Lean developers. SorryDB aims to measure useful contribution to active projects, reduce benchmark saturation, and make temporal contamination auditable (Sections 1 and 3; Appendix J).

## 5. Inputs and outputs

- **Input:** repository metadata, pinned checkout, Lean file, target coordinates, local goal state, and depending on the method compiler feedback and LeanSearch results.
- **Output:** a Lean term/tactic block replacing one `sorry`.
- **Acceptance:** the modified file compiles, the `sorry` count falls by exactly one, and every remaining `sorry` keeps the same goal (Appendix F).

## 6. Formalization granularity

One proof obligation, including local intermediate goals. This is finer than theorem-level whole-proof generation and much finer than repository repair.

## 7. Lean/Mathlib version

Each task retains its source project's Lean version; Figure 7 shows most tasks on Lean 4.22, 4.24, 4.26, and 4.27.0-rc1. Mathlib and dependency revisions are repository-specific. There is no single benchmark-wide Mathlib commit.

## 8. Dataset construction

The indexer scans Reservoir-listed active Lean repositories, traverses main and work-in-progress branch tips, extracts `Prop`-valued `sorry` occurrences with Lean REPL tooling, checks that the pinned project builds, and deduplicates exact formal goals while retaining the most recent occurrence (Section 3.1; Appendix D). SorryDB-2601 contains 5,663 tasks from 78 repositories: 3,099 formalization, 1,037 pedagogical, 797 benchmark, 616 library, and 114 tooling tasks (Table 1).

![SorryDB extraction pipeline](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0016-sorrydb/figures/figure-1-p001.png)

## 9. Train/dev/test split

No training split is defined. The paper evaluates 1,000 tasks selected by cycling through repositories and taking recent holes by `blame_date`, balancing recency with repository diversity (Appendix G). This evaluation set is not a hidden holdout and remains public after release.

## 10. Contamination controls

The snapshot pins `blame_date` and proposes model-cutoff filtering, goal-state hashing across releases/training sets, and repository-level allowlist auditing (Appendix J). These are useful controls but not a completed model-specific contamination study. Public GitHub tasks can still enter later training corpora.

## 11. Method

The contribution is a benchmark plus verifier, not a new prover. Baselines include deterministic tactics, one-shot general/specialized models with `pass@32`, self-correcting loops with up to 16 attempts, and a Gemini Flash 3 agent that can query LeanSearch. Each iterative attempt is compiled in the actual repository; errors and the pre-error proof state feed the next attempt (Sections 3-4).

## 12. Agent state, actions, observations and tools

- **State:** target goal, surrounding file/project, prior candidate, compiler message, and proof state.
- **Actions:** propose a replacement, optionally search Lean libraries, inspect feedback, and revise.
- **Observations:** project build outcome, Lean errors, current goal, and retrieval results.
- **Tools:** LeanInteract/REPL, `lake build`, LeanSearch, tactic suite, and repository runner.

## 13. Retrieval component

The agentic configuration gives a Gemini Flash proposer LeanSearch and allows up to five tool rounds per iteration. Deterministic `exact?` also acts as library search. Retrieval helps some tasks but hurts the Brownian-motion case by encouraging a hallucinated `continuous_comp`; the paper does not report retrieval recall, query logs, or a frozen index (Section 4.2; Figure 5).

## 14. Verifier/compiler feedback

Feedback is the dominant empirical factor. Gemini Flash rises from 10.8% `pass@1` / 20.5% `pass@32` to 27.9% in a 16-step self-correction loop; Claude rises from 7.8% / 15.4% to 27.1%. The verifier also explicitly rejects unchanged holes and `sorryAx`-style bypasses, though the authors call for a stronger kernel-level checker (Sections 3.2, 4.1, 5; Appendix F).

## 15. Memory

Iteration history and current feedback are carried within one task. No cross-task learned memory, verified patch store, or longitudinal retrieval cache is evaluated.

## 16. Search/planning

The self-correcting loop is reactive rather than tree search. The agentic variant uses ReAct-style search before proposing code, but there is no explicit dependency planner or learned choice between definition unfolding and lemma retrieval.

## 17. Reward or selection signal

No training reward is introduced. Candidate selection is binary repository verification. Appendix K additionally fits a Bradley-Terry model to per-task outcomes to obtain task and prover Elo ratings.

## 18. Baselines

`trivial`; a deterministic tactic portfolio; GPT-5.2, Claude Opus 4.5, Gemini Flash 3, Gemini Pro 3, Qwen 3; Kimina Prover 8B and Goedel-Prover-V2 32B; Claude/Gemini self-correction; and Gemini Flash + LeanSearch agentic. These methods differ substantially in model, calls, tools, and token budget.

## 19. Metrics

`pass@1`, `pass@32`, 16-iteration solve rate, success by repository class, union coverage, token/input-output usage, estimated dollar cost, and Elo. The paper reports no paired confidence intervals or repeated-run variance.

## 20. Main quantitative results

Table 2 reports: tactics 8.4%; GPT-5.2 6.2/13.2%; Claude Opus 4.5 7.8/15.4%; Gemini Flash 3 10.8/20.5%; Gemini Pro 3 11.0/20.5%; Qwen 3 5.0/8.1%; Kimina 1.8/7.7%; Goedel 2.7/11.3% (`pass@1/pass@32`). At 16 iterative calls, Claude SC reaches 27.1%, Gemini SC 27.9%, and Gemini agentic 30.3%. The union of all systems solves 35.7%.

![Success by repository category](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0016-sorrydb/figures/figure-2-p006.png)

Formalization tasks are hardest; specialized Mathlib/competition provers transfer poorly outside benchmark repositories. Figure 2 labels 559 formalization tasks, whereas Table 1 lists 562, an unresolved three-item discrepancy.

## 21. Ablations

The practical comparisons are one-shot vs parallel sampling vs iterative feedback and self-correction vs self-correction + search. Search adds 2.4 percentage points over Gemini SC, but success sets are not nested. There is no matched-token ablation, no frozen-search/no-search repeated trial, and no isolation of proof-state feedback from compiler text.

## 22. Cost and compute

Appendix I reports total estimated costs: GPT-5.2 $313.39; Claude one-shot $1,101.26; Gemini Flash one-shot $1,989.26; Gemini Pro $5,614.34; Qwen $171.23; Claude SC $1,891.14; Gemini SC $791.65; Gemini agentic $967.24. Self-hosted Kimina/Goedel values are upper bounds. Hardware, concurrency, wall-clock time, exact decoding, and seeds are unreported. Calls are therefore not an equal-cost proxy.

## 23. Failure taxonomy

Failures include wrong/nonexistent project or Mathlib identifiers, inability to use project-local abstractions, syntax/elaboration errors, incomplete proof skeletons, proof-middle context misunderstanding, version mismatch, and verifier bypass attempts. Figure 5's Càdlàg example contrasts a `sorry`-filled outline, a hallucinated search result, and a successful direct construction of `IsCadlag` fields.

## 24. Semantic-faithfulness evaluation

Not applicable to source-statement autoformalization: targets are already formal. Kernel acceptance establishes a proof of the pinned target, not that the target statement was faithful to an informal source or that the task is mathematically useful. The dataset also excludes non-`Prop` holes because no automatic correctness oracle is available.

## 25. Code/data availability

The public Apache-2.0 repository provides the SorryDB-2601 snapshot, 1,000-task split, indexer, runners, strategies, verifier, and tests. Audited HEAD on 2026-07-16 is `83bd1976b2c0891dfd6dc997cd61956df7005a7f`; the PDF does not name the exact experiment commit. The current README itself disagrees with the PDF on Kimina `pass@1/pass@32` and describes the snapshot parenthetically as "2601 sorries," so the paper tables and frozen JSON must remain the evidence of record.

## 26. Reproduction difficulty

**High.** Data and code are strong, but replaying 1,000 tasks requires many historical repositories/toolchains, large dependency builds, proprietary model snapshots, LeanSearch, API keys, and unreported seeds/decoding. Exact reported numbers remain impossible without the paper code revision and raw trajectories.

## 27. Strongest contribution

A dynamic, content-addressed real-project benchmark whose verifier checks one-hole removal rather than treating `lake build` as sufficient. It exposes domain shift and makes feedback/tool complementarity measurable.

## 28. Strongest limitation

The central method comparison conflates model strength, token cost, compiler calls, search access, and iteration topology. It supports "feedback matters" but not a clean causal effect size.

## 29. Claims not supported by experiments

- Dynamic snapshots mitigate contamination, but no tested model is filtered by a documented training cutoff.
- The agent is most performant on this protocol, not uniformly better; Figure 4 shows unique wins by other methods.
- Practical usefulness is inferred from real repositories; no maintainer study or merged-patch outcome is measured.
- The proposed Elo supports relative tracking, but cross-snapshot calibration is not yet demonstrated empirically.

## 30. Direct implication for my project

P07 should use SorryDB as a repository-realism slice and freeze task environments/checksums. P10 must include feedback-only, search-only, and full-agent controls at matched tokens/compiler calls. P05 needs a decision policy for when search helps, while P06 must distinguish durable verified patch memory from within-task transcript memory.

## 31. Possible reusable implementation

Reuse the snapshot manifest, exact-goal deduplication, one-hole verifier, repository category labels, tactic portfolio, and per-task outcome matrix. Add a kernel checker, trajectory JSONL, compiler/tool counters, retrieval provenance, and environment build cache.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | high | Real compiler-guided local hole repair is already evaluated, though edit representation is not. |
| P02 Sketch2Lean-IR | low | Statements are fixed; no structured statement IR. |
| P03 LeanSpec-Critic | low | No NL/formal semantic critic. |
| P04 ProvableForm | low | No candidate statement selection. |
| P05 AdaRetrieve | high adjacency | LeanSearch and `exact?` are evaluated, but adaptive routing remains open. |
| P06 PatchMem | medium-high | Iterative history exists; persistent cross-task verified memory does not. |
| P07 DynAlignBench | critical | Direct dynamic real-world benchmark with frozen snapshots. |
| P08 LemmaMiner | medium | Unsolved clusters could motivate missing lemmas, but no mining method is proposed. |
| P09 RepoCoherence | medium | Repository environment is central, but cross-file patch coherence is not scored. |
| P10 AgentEvalLean | critical | Direct agent/non-agent evaluation and cost evidence; stronger causal controls are required. |

## 33. One experiment this paper makes necessary

On a frozen 200-task stratified subset, run one base model under single-shot, `pass@k`, feedback-only, search-only, feedback+search, and deterministic-tactic portfolio conditions with identical total tokens, compiler calls, wall-clock cap, temperature, and stopping rules. Report paired task outcomes, category macro-averages, success-set overlap, retrieval queries, repeated calls, and cost.

## 34. Questions or contradictions requiring cross-paper checking

1. Do P0017's memory/search gains survive on SorryDB under the same model and budget?
2. Does P0039's repository dependency depth explain SorryDB failures beyond repository category?
3. Why do Figure 2 and Table 1 disagree on 559 vs 562 formalization tasks?
4. Why do Table 2, Table 6, and the current README disagree on Kimina accuracy (1.8/7.7%, 6.6%, and 1.0/6.6%)?
5. Can P0011/P0036 compile-versus-semantics diagnostics be adapted when the target theorem itself may be a flawed specification?
6. What exact code revision, prompts, model snapshots, LeanSearch index, and seeds generated the released result table?
