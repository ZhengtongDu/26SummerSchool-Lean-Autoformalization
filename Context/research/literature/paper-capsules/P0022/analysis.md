# P0022 - Numina-Lean-Agent: An Open and General Agentic Reasoning System for Formal Mathematics

> Evidence basis: arXiv:2601.14027v1 PDF, downloaded and visually audited on 2026-07-16. PDF SHA-256: `0ad6b600dd7f0c53753215103df43582aa012e2b93ae05e82dd4ce9a60e4899d`. This audit deliberately follows the inspected 8-page v1 and does not import quantitative claims from later versions.

## Personal assessment

The paper is a useful architecture foil for P10: it treats a general coding agent as the controller and exposes Lean, retrieval, informal reasoning, and discussion through MCP. The 12/12 Putnam result demonstrates an impressive high-budget capability ceiling, but the evidence is a small single-run showcase with closed Claude Code/Opus dependencies, sparse configuration details, and no statistical repetition. Its most transferable lesson is tool routing plus recursive Blueprint refinement, not the raw solve rate.

## 1. Citation and version

Junqi Liu, Zihao Zhou, Zekai Zhu, Marco Dos Santos, Weikun He, Jiawei Liu, Ran Wang, Yunzhou Xie, Junqiao Zhao, Qiufeng Wang, Lihong Zhi, Jia Li, and Wenda Li. *Numina-Lean-Agent: An Open and General Agentic Reasoning System for Formal Mathematics*. arXiv:2601.14027v1 [cs.AI], 20 January 2026.

## 2. Publication status

The inspected file is an arXiv v1 preprint. It does not state an accepted venue in the PDF itself; later publication metadata should not be retroactively attributed to this version.

## 3. Problem definition

Build a general coding-agent system that can autonomously solve Lean proof tasks and support longer formalization projects by selecting tools based on the current obstacle. The controller should interact with Lean's kernel/LSP, retrieve library theorems, obtain informal proof plans, discuss alternatives with other models, isolate hard subgoals, and recursively revise a project Blueprint.

## 4. Why the problem matters

Task-specific prover pipelines are difficult to extend to new domains/tools and many are closed. Coding agents already offer file editing, iterative debugging, planning, and tool use. MCP provides a plug-and-play boundary where a stronger base model can replace the controller without retraining a formal prover (Introduction).

## 5. Inputs and outputs

- **Input:** Lean project/files, formal goals and diagnostics, optional natural-language problem or Blueprint/human hint.
- **Actions/tools:** inspect goals/diagnostics, run code, local/Loogle/LeanDex search, request informal proof, discuss with external models, edit files, and spawn a subagent.
- **Output:** Lean code accepted by the kernel, plus Blueprint/progress artifacts in the long-horizon case. The paper reports no standardized machine-readable trajectory output.

## 6. Formalization granularity

The Putnam evaluation is theorem-level proof completion from formal statements supplied by Seed-Prover 1.5. The Brascamp-Lieb case is project/document-scale formalization with definitions, intermediate lemmas, and a main theorem. The system can revise a statement during research formalization, so task boundaries are less fixed than in benchmark provers.

## 7. Lean/Mathlib version

LeanDex targets Lean v4.26.0 and indexes packages including Mathlib and FLT. The PDF does not state an exact Mathlib commit, Lean toolchain manifest, or Putnam statement revision beyond saying statements come from Seed-Prover 1.5.

## 8. Dataset construction

Putnam 2025 contains 12 problems (A1-A6, B1-B6). The authors use formal statements supplied by Seed-Prover 1.5 and compare Aristotle, Seed-Prover 1.5, and AxiomProver. The case study is the authors' *Effective Brascamp-Lieb Inequalities* preprint; it is not a benchmark with a frozen split. Appendix A includes the main theorem statement and a self-correction example.

## 9. Train/dev/test split

No task-specific training is performed and no train/dev/test split is used. All 12 Putnam problems are evaluation targets. The paper does not report a held-out set for tool-routing or Blueprint decisions, and the Brascamp-Lieb run is a single collaborative case study.

## 10. Contamination controls

Internet search is disabled for all API calls and operations are strictly sequential, reducing direct web leakage. The base models are proprietary and their pretraining exposure to Putnam statements/proofs is not audited. Baseline results appear as reported comparisons rather than uniformly rerun, so contamination and environment parity remain unresolved.

## 11. Method

The controller is Claude Code, with Numina-Lean-MCP exposing: (i) Lean-LSP-MCP semantic awareness (`lean file outline`, `lean goal`, diagnostics), (ii) code execution/parallel-at-a-node exploration (`lean run code`, `lean multi attempt`), (iii) local search and Loogle, (iv) LeanDex semantic search across packages, (v) an Informal Prover with Gemini-3-Pro-Preview Generator/Verifier refinement (up to 20 rounds; three independent verifier passes), and (vi) a Discussion Partner for alternative strategies. For long proofs, a subagent isolates a bottleneck; a Blueprint records definitions, intermediate lemmas, final theorem, and `\uses{...}` dependencies, then is revised from Lean feedback.

## 12. Agent state, actions, observations and tools

- **State:** current Lean files/goals, diagnostics, search results, informal suggestions, discussion context, Blueprint, and human hints.
- **Actions:** inspect/edit/run code, issue local/semantic searches, call Informal Prover or Discussion Partner, create subagent, revise Blueprint.
- **Observations:** kernel diagnostics, goal states, compile success/failure, retrieved declarations, model feedback, and human comments.
- **Tools:** Lean-LSP-MCP, LeanDex, Loogle/local search, Informal Prover, Discussion Partner, Claude Code subagents.

## 13. Retrieval component

LeanDex is an agentic semantic search tool built on LeanExplore, intended to overcome Loogle's strict query format and local-search scope. It targets Lean v4.26.0 and multiple packages (Mathlib, FLT); the PDF does not report embedding model, index size, reranker, top-k, retrieval recall, latency, or snapshot hash. Retrieval is therefore a tool capability, not an independently evaluated component in this v1.

## 14. Verifier/compiler feedback

Lean-LSP-MCP exposes authoritative goal and diagnostic messages, isolated code execution, and multi-attempt trials. Blueprint refinement explicitly uses missing lemmas, typeclass failures, and interface mismatches as feedback. Final success is a Lean-checked proof; the paper does not report a separate semantic-faithfulness evaluator for the fixed Putnam statements.

## 15. Memory

The persistent project artifact is the Blueprint and evolving Lean repository; local files and progress summaries provide working memory. Subagents isolate context rather than creating a reusable cross-task patch memory. The PDF does not specify retrieval-cache lifetime, memory serialization, or replay experiments.

## 16. Search/planning

Planning is model-driven and opportunistic: the controller chooses tools and order. Blueprint generation adds an explicit dependency DAG for long-horizon work; subagents decompose A5 into independently solvable subgoals. There is no learned planner, fixed search tree, or published stopping policy.

## 17. Reward or selection signal

No training reward is used. Tool/strategy selection is implicit in Claude Code's reasoning. Candidate informal proofs are accepted only after three independent verifier passes; Lean code is accepted when diagnostics are clean. The paper reports approximate dollar budgets and wall-clock time, not a formal utility or cost-normalized objective.

## 18. Baselines

Putnam comparison includes Aristotle, Seed-Prover 1.5, and AxiomProver. Table 2 compares Numina's B4 informal-prover iterative refinement with independent sampling under equal call count: iterative refinement solves in five rounds while independent sampling fails within ten. A5 uses a GPT-5.2 informal hint plus a subagent, but no separate no-subagent quantitative baseline is reported.

## 19. Metrics

The paper reports binary theorem solved/not solved, per-problem minutes, and final Lean code lines after removing comments/blank lines. It also reports approximate per-problem budgets. There are no confidence intervals, repeated-run variance, token counts, compiler-call counts, retrieval metrics, or semantic-faithfulness labels.

## 20. Main quantitative results

Table 1: Numina-Lean-Agent solves all 12 Putnam 2025 problems, matching AxiomProver, versus Aristotle 10/12 and Seed-Prover 1.5 11/12. Table 3 times (minutes) for Numina are A1/A2/A3/A4/A5/A6/B1/B2/B3/B4/B5/B6 = `97/30/44/169/2040/89/55/142/30/308/88/797`; A5 and B6 dominate cost. Table 4 code lengths are `365/401/422/605/3263/835/328/690/292/648/929/1820` lines. The Brascamp-Lieb case reports >8,000 Lean lines and ~70 new definitions/lemmas/theorems over less than two weeks of intermittent collaboration.

![Numina-Lean-Agent overview](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0022-numina-lean-agent/verified/figure-1-p002-verified-20260716.png)

![Putnam timing and code-length tables](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0022-numina-lean-agent/verified/results-p005-verified-20260716.png)

## 21. Ablations

The v1 PDF contains one controlled Informal Prover comparison: equal total calls, iterative refinement completes B4 in five rounds, independent sampling fails within ten. It also describes A5's subagent strategy qualitatively. There is no numerical base-model, coding-agent, LeanDex, Discussion Partner, or subagent ablation table in this inspected version; those claims must not be inferred from later summaries.

## 22. Cost and compute

Default budget is approximately $50/problem, A5 approximately $1,000, and B6 approximately $300; authors caution these are relative effort estimates rather than exact accounting. All calls are sequential and internet search disabled. No GPU/CPU hardware, API model snapshot, temperature, token cap, wall-clock measurement protocol, compiler timeout, or total call count is reported. LeanDex's v4.26.0 index build cost is not reported.

## 23. Failure taxonomy

The paper's qualitative limitations identify overly long/poorly structured generated code, type-level conversion bottlenecks (e.g., Real to NNReal), and mismatch between functional correctness and Mathlib-style elegance. Long contexts can cause instruction-following degradation, motivating subagents. The v1 evaluation does not publish a per-attempt error taxonomy or failure trajectories.

## 24. Semantic-faithfulness evaluation

None for Putnam: formal statements are supplied as inputs, so 12/12 means proof completion, not natural-language faithfulness. The Brascamp-Lieb case demonstrates useful statement self-correction (adding `hβ_empty : β = 0` for a zero-dimensional case), but revisions are not independently audited with a semantic contract or human acceptance rate.

## 25. Code/data availability

The abstract states that Numina-Lean-Agent and all solutions are released at `https://github.com/project-numina/numina-lean-agent`. The PDF also links the component `https://github.com/oOo0oOo/lean-lsp-mcp`. It does not identify a commit, environment lock, full tool configuration, Lean project bundle, or trajectory archive for the reported run.

## 26. Reproduction difficulty

High. The architecture is conceptually clear and the component MCP repository is linked, but the best controller/base model (Claude Code/Opus 4.5), Gemini verifier, GPT-5.2 hint, LeanDex index, prompts, API snapshots, budgets, and exact Lean/Mathlib revisions are not frozen. A 12/12 rerun can be expensive and stochastic.

## 27. Strongest contribution

A practical general-coding-agent interface for formal mathematics: kernel feedback, semantic retrieval, informal planning, discussion, subtask isolation, and Blueprint revision can coexist under one controller. The strict sequential/no-web setting makes the capability claim more interpretable than an unrestricted web agent.

## 28. Strongest limitation

The evidence is a high-budget showcase, not a causal agent study. Without repeated runs, matched budgets, component ablations, or open index snapshots, it is impossible to attribute 12/12 to Claude Code orchestration versus base-model strength, tool coverage, or sheer computation.

## 29. Claims not supported by experiments

- “Open and general” is not equivalent to independently reproducible: core model/runtime and index details remain unspecified in v1.
- State-of-the-art and baseline timing comparisons are not same-environment reruns.
- Brascamp-Lieb's 8,000 lines demonstrate scale, not productivity, correctness quality, or maintainer acceptance.
- Dynamic statement revision is useful but could permit target weakening without a formal semantic-preservation gate.
- Tool plug-and-play is architectural intent; no cross-domain or cross-agent transfer experiment is reported.

## 30. Direct implication for my project

P10 should use Numina as an architecture comparator but enforce matched base model, token/compiler-call budgets, and independent component switches. P05 can test whether LeanDex-style retrieval is actually selected when compiler/error signals indicate a knowledge bottleneck. P09/P07 should record Blueprint revisions and statement diffs as auditable project artifacts.

## 31. Possible reusable implementation

Reuse the MCP tool taxonomy, Lean diagnostic/goal/run-code loop, Informal Prover three-pass verifier protocol, Blueprint DAG format, subagent isolation, and per-task budget fields. Add deterministic tool routing logs, prompt/model/index hashes, semantic statement-diff review, token/compiler counts, and repeated paired runs.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | medium | Compiler repair is present, but edits are unconstrained whole-file coding. |
| P02 Sketch2Lean-IR | low | Blueprint is planning text, not a typed statement IR. |
| P03 LeanSpec-Critic | low | No independent semantic-faithfulness evaluator. |
| P04 ProvableForm | medium | Agent can revise statements, but no candidate proofability benchmark. |
| P05 AdaRetrieve | medium-high | LeanDex is retrieval inside an agent, without adaptive retrieval evaluation. |
| P06 PatchMem | medium | Blueprint/repository memory is related, but no verified patch replay. |
| P07 DynAlignBench | medium | Long-horizon/cost evidence, but no dynamic semantic labels. |
| P08 LemmaMiner | low-medium | Human/agent lemma creation is qualitative, not repeated-failure mining. |
| P09 RepoCoherence | high adjacency | Project-scale formalization and Blueprint dependencies overlap the task boundary. |
| P10 AgentEvalLean | **high** | Direct general coding-agent formalization comparator. |

## 33. One experiment this paper makes necessary

Run a factorial, paired evaluation of minimal compiler loop, retrieval, informal planner, discussion, subagent, and Blueprint on a frozen Lean task set. Keep the same base model, total tokens, compiler calls, wall-clock cap, and web-disabled environment. Report success, first-error category, tool-call sequence, statement changes, code length, cost, and semantic audit; include a no-statement-edit guard and human approval condition.

## 34. Questions or contradictions requiring cross-paper checking

1. How much of Numina's 12/12 remains with an open coding agent and the same base model under matched token/call budgets?
2. Does LeanSearch v2 or TheoremGraph improve Numina's LeanDex decisions when the controller sees compiler errors?
3. Can Blueprint revisions be constrained so that statement changes never silently weaken the intended theorem?
4. Are A5/B6 costs dominated by missing library lemmas, context length, or model/tool routing, and do subagents reduce cost under equal budgets?
5. Does the system's long-horizon advantage survive repository-scale, time-split benchmarks rather than 12 fixed Putnam statements?

