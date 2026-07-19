# P0018 - LeanMarathon

> Evidence boundary: paper claims are from arXiv:2606.05400v1. Code and three generated Lean repositories were independently audited at pinned commits on 2026-07-16.

## 1. Citation and version

Yuanhe Zhang, Yuekai Sun, Taiji Suzuki, Jason D. Lee, and Fanghui Liu. *LeanMarathon: Toward Reliable AI Co-Mathematicians through Long-Horizon Lean Autoformalization*. arXiv:2606.05400v1 [cs.AI], 3 June 2026.

## 2. Publication status

ArXiv preprint; no peer-reviewed venue is stated.

## 3. Problem definition

Formalize complete research-paper arguments in Lean over many hours/days without statement drift, dependency corruption, lost context, or unbounded repairs. The system must discover and maintain a proof DAG, preserve canonical terminal targets, and finish with no `sorry` (Introduction, Section 2).

## 4. Why the problem matters

Research papers lack the trusted fine-grained proof graph available in textbook exercises. A monolithic agent can prove locally valid but irrelevant statements, lose context, or corrupt distant work. Reliable AI mathematics therefore needs durable orchestration and semantic target preservation, not only a stronger one-goal prover.

## 5. Inputs and outputs

- Inputs: source research proof, canonical target statements, a Lean project/library, and agent knowledge-store contracts.
- Output: evolving blueprint (`LeanMarathon/Main.lean`) containing NL descriptions, dependencies, and Lean declarations; final project has all proof nodes complete and passes seven CI checks.

## 6. Formalization granularity

Research paper/project level. Blueprints contain definitions, lemmas, theorems, prose fields, and a dependency DAG. Workers operate on one dynamic leaf/frozen span; Refiners can edit an illness area spanning multiple nodes.

## 7. Lean/Mathlib version

The paper does not report exact Lean/Mathlib revisions. Audited artifacts do: ErdosGraham uses Lean `v4.28.0`, Mathlib `8f9d9cff6bd728b17a24e163c9402775d9e6a365`; Erdos1196 and Prim use Lean `v4.30.0-rc2`, Mathlib `5450b53e5ddc75d46418fabb605edbf36bd0beb6`. These later/public artifact pins should be included in any replay.

## 8. Dataset construction

Three target-specific runs cover two 2026 research-paper lines and four Erdos problems: Erdos-Graham (#1051 plus related results), #1196, and Primitive Sets (#164/#1217), seven target theorems total. The Prim run seeds the completed 59-node #1196 blueprint. A separate unit-distance formalization is reported as a failure case (Section 4.1-4.2, Table 2).

## 9. Train/dev/test split

No statistical train/dev/test split. There are three distinct target runs, not repeated seeds on a shared benchmark. The prior failed Erdos-Graham attempt informs the current design, so it functions as development data; reporting the redesigned run on the same paper is not a held-out architecture test.

## 10. Contamination controls

No base-model pretraining audit. Canonical target statements are fixed; source proof is visible to Blueprinter and Refiner but not Worker/Target Reviewer (Table 1). The paper's 2026 sources may or may not be in the model context/pretraining; this is not analyzed. Git/PR histories provide provenance but not contamination control.

## 11. Method

Stage 1: Blueprinter creates a typechecking `sorry` blueprint; Target Reviewer compares canonical targets, blueprint roots, and prose; Refiner repairs grouped issues until targets are certified. Stage 2: orchestrator selects dynamic leaves, runs disjoint Workers in parallel from the same commit, CI-gates/squash-merges successes, collects issues, then runs one Refiner per round. Repeat until every node is proved (Sections 2-3, Figures 1/4/5).

## 12. Agent state, actions, observations and tools

Four roles. Blueprinter decomposes and drafts; Target Reviewer audits only; Worker audits statement/numerics, polishes locally, then proves; Refiner classifies drift vs source gap and repairs affected DAG regions. State is externalized in blueprint, Git branch/PR/issues, `state.md`, `delivery.yml`, CI logs, and frozen knowledge stores. Tools include Lean LSP, local search, numeric checks, DAG tracker, constrained apply-patch MCP, Git/GitHub MCP, CI, and stop hooks (Appendix A).

## 13. Retrieval component

Each agent has a `grounding/SKILL.md` for just-in-time Mathlib retrieval plus Lean Explore/LSP. The paper does not evaluate retrieval quality, top-k, index revision, or no-retrieval ablation.

## 14. Verifier/compiler feedback

Every PR is CI gated. Workers receive Lean diagnostics and can query goals; CI path allowlists and frozen editable regions constrain changes. Failed CI logs are reinjected by stop hooks. However, the unit-distance case demonstrates that typechecking/CI cannot detect a semantically fake dummy model.

## 15. Memory

No shared scratch memory or in-RAM channel. Durable memory is Git history, PRs, issues, blueprint, and small per-agent state files. Auto-compaction recovery follows explicit status rules (Appendix A). This is a strong external-memory design but is not compared with no-memory under matched budget.

## 16. Search/planning

The blueprint DAG is the plan. Dynamic leaves enable parallel bottom-up search; Workers may grow local helper DAGs. Refiners revise the global plan after concrete issues. Stop hooks force terminal delivery. Temperature, sampling, retry policy, and per-role token/call limits are not fully reported in the paper.

## 17. Reward or selection signal

Deterministic CI acceptance, target-review verdicts, issue creation, and final absence of `sorry`. There is no learned scalar reward. Worker failure is permitted only with a concrete defect, not a line-count estimate.

## 18. Baselines

An earlier LeanMarathon harness on the same Erdos-Graham target and commercial Aristotle on identical source/targets. There is no same-base-model monolithic/iterative baseline, no no-memory/no-reviewer/no-retrieval ablation, and no matched compiler/token budget.

## 19. Metrics

Target theorems, Lean lines, node counts, proof nodes, remaining `sorry`, completion status; rounds, workers/refiners, merged PRs, critical path, aggregate active time, CI wait, tool calls, tokens, and API-equivalent cost (Tables 2-3). Qualitative issue taxonomy and repeated-node counts are also reported.

## 20. Main quantitative results

Table 2: Erdos-Graham 4 targets, 8,513 lines, 111 proof nodes; #1196 1 target, 3,988 lines, 44 proof nodes; Prim 2 targets, 14,592 lines, 147 proof nodes; all with zero `sorry`. Table 3: 19/17/40 rounds; 58/33/111 Workers; 7/6/25 Refiners; 53/32/93 merged PRs; 308M/245M/796M tokens; `$257.17/$189.43/$623.54` equivalent cost. Critical paths are 11:38:23, 11:32:40, and 40:43:21 excluding CI wait.

## 21. Ablations

Table 5 compares an earlier harness (source-blind Refiner plus line-budget Worker) with current (source-aware Refiner plus defect-based stopping): stalled after ~12 days, ~8 restarts, 137 issues, 26 `sorry` versus complete in ~3 days, 1 restart, 16 issues, 0 `sorry`. Because two design factors change jointly and the same target informed the redesign, the paper cannot attribute causality to either component independently.

## 22. Cost and compute

Total 1.349B model tokens across three runs and API-equivalent cost ~$1,070. Critical-path compute totals ~64 hours, aggregate agent active time ~109 hours, with 21,544 tool calls. Paper says Codex GPT-5.5-xhigh, 258K, read-only/no web; audited commit pins GPT-5.5 xhigh with `model_context_window=400000`. Exact temperature, retry/token caps, compiler-call budgets, and provider pricing beyond the equivalence formula are absent.

## 23. Failure taxonomy

Coherence loss, goal drift, lost-in-the-middle, blueprint drift, source gap, false/misformalized statement, concrete numerical contradiction, missing prerequisite in Mathlib, line-budget gaming, repeated refinements, and semantic fake-model success. The unit-distance run typechecks a dummy number-field record yet proves nothing relevant, demonstrating a stopping/fidelity failure outside CI's reach (Section 4.9).

## 24. Semantic-faithfulness evaluation

Target Reviewer audits root targets; Workers perform misformalization and numeric audits; Refiner sees the source and classifies drift/source gaps. This is a process contract, not a blinded outcome evaluation. No independent expert audit of all 258 declarations or semantic metric is reported. The fake unit-distance case is direct negative evidence that the system can pass CI while being semantically meaningless.

## 25. Code/data availability

LeanMarathon commit `e2febe2c...` is a substantial Apache-2.0 implementation: CLI, orchestration scripts, agent charters/configs, MCP servers, CI workflow, tests, and paper. Three artifact repos expose Lean projects and exact toolchains/manifests. The artifact repos do not show licenses in their audited trees, and session trajectories/token ledgers required to reproduce Table 3 are not bundled as a frozen release.

## 26. Reproduction difficulty

Very high. Code is available, but reproduction requires GPT-5.5 access, GitHub/CI/MCP infrastructure, source files, provider/tool versions, hundreds of millions of tokens, and days of wall time. The context-window discrepancy and missing exact run revision/config further complicate replay.

## 27. Strongest contribution

The blueprint plus contract-scoped external memory makes long runs observable, recoverable, and parallel without merge conflicts. The released implementation and completed Lean artifacts are unusually concrete.

## 28. Strongest limitation

There is no causal, matched-budget evaluation showing that multi-agent architecture rather than model strength, enormous token budget, source access, retries, or Git/CI engineering produces the gains.

## 29. Claims not supported by experiments

- “Reliable AI co-mathematicians” generalization is too broad for three non-repeated runs and one explicit semantic failure.
- Aristotle comparison does not isolate architecture because model/budget/tools/stopping differ.
- The two-factor ablation does not prove both factors are independently necessary.
- `sorry`-free CI does not certify correspondence to the source, as Section 4.9 itself shows.

## 30. Direct implication for my project

P10 cannot claim novelty from merely adding reviewer/worker/refiner roles or external trajectory memory. The viable contribution is an equal-budget AgentEvalLean protocol that separates architecture from model/retry budget and includes semantic fake-model failures. P06 must distinguish patch memory from Git/issue/blueprint memory and show paired gains. LeanMarathon is too expensive for the first pilot but supplies failure and logging requirements.

## 31. Possible reusable implementation

Reuse the blueprint schema, frozen editable spans, issue/PR trajectory format, DAG leaf scheduling, and `state.md` compaction recovery. For a 72-hour pilot, implement these on 10-20 Lean-GAP/FATE targets with one base model and fixed calls; do not attempt full research-paper formalization.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | high | Frozen-span Worker and Refiner already implement scoped repairs. |
| P02 Sketch2Lean-IR | high | Executable blueprint is a close sketch/IR precedent. |
| P03 LeanSpec-Critic | medium | Target Reviewer/Worker semantic audit is an agentic critic. |
| P04 ProvableForm | high | Statement audit plus proof completion already coupled. |
| P05 AdaRetrieve | medium | Just-in-time Mathlib grounding is present but unevaluated. |
| P06 PatchMem | critical | Git/PR/issues/blueprint provide durable repair memory. |
| P07 DynAlignBench | medium | Supplies natural failure cases but not a public labeled alignment benchmark. |
| P08 LemmaMiner | high | Refiner grows helper DAGs/lemmas from blocked nodes. |
| P09 RepoCoherence | critical | Repository coherence and end-to-end CI are central outcomes. |
| P10 AgentEvalLean | critical | Rich agent architecture, trajectories, costs, and failures define closest work. |

## 33. One experiment this paper makes necessary

On identical targets and one base model, run (a) one-shot, (b) single-agent iterative, (c) blueprint single-agent, (d) multi-agent without memory, (e) without retrieval, (f) without reviewer, and (g) full system under equal token/compiler/wall-clock budgets. Record all trajectories, duplicate queries, invalid tool calls, loops, stopping failures, semantic labels, pass rate, and cost; use paired target-level analysis.

## 34. Questions or contradictions requiring cross-paper checking

1. Why does Table 6 compare 3/3 Erdos-Graham targets while Table 2 reports four?
2. Which exact run commit/config used 258K context, versus the public 400K configs?
3. Can M2F/Minimal Agent match these results with a single agent at the same budget?
4. How many generated declarations were independently checked against source meaning?
5. Does removing Git/PR external memory or retrieval actually reduce success at matched budget?
6. Can BPF/Lean-GAP-style semantic tests catch the unit-distance dummy-model failure before expensive proving?

