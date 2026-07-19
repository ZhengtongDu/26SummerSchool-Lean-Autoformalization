# P0039 - VeriSoftBench

> Evidence boundary: paper claims below are from arXiv:2602.18307v1, 17 pages, SHA-256 `4f60ff2aa402fd936f7a6adce1486e46431f10f8858c010fcd8e0b9508de7065`, downloaded, text-extracted, and visually audited on 2026-07-16. Repository observations are a separate audit at `0c3d7931433bfa5dfa5c04259e6660cf62f178c8`.

## 1. Citation and version

Yutong Xin, Qiaochu Chen, Greg Durrett, and Isil Dillig. *VeriSoftBench: Repository-Scale Formal Verification Benchmarks for Lean*. arXiv:2602.18307v1 [cs.SE], 20 February 2026.

## 2. Publication status

Preprint. The PDF does not claim an accepted conference or journal venue.

## 3. Problem definition

Given a proof obligation embedded in a real Lean 4 formal-methods repository, synthesize a valid proof while using project-specific definitions and multi-module dependencies. The benchmark compares oracle-curated dependency context with full repository context (Sections 1, 3.2).

## 4. Why the problem matters

Mathlib-centric theorem benchmarks repeatedly use shared mathematical abstractions. Software verification and programming-language metatheory instead define bespoke semantics, invariants, DSLs, and helper libraries. The key difficulty becomes navigating long, local dependency chains rather than recognizing standard Mathlib lemmas (Figures 1 and 3).

## 5. Inputs and outputs

- **Base input:** target theorem, imports, and local file content preceding the theorem.
- **Curated context:** definitions and lemma statements directly used by the ground-truth proof plus their transitive definition closure; proof bodies are elided.
- **Full context:** all repository definitions and lemma statements, truncated when necessary; proof bodies are elided.
- **Output:** proof body and optional fully proven invented lemmas in a fixed tagged format.

## 6. Formalization granularity

Theorem-level proof generation inside a pinned project. The task preserves repository APIs and cross-file structure but does not ask the model to edit arbitrary files or build an entire feature.

## 7. Lean/Mathlib version

Each task uses the original repository's toolchain. The evaluation pre-builds environments and compiles with that source version. The Aristotle-compatible subset is manually aligned to Mathlib/Lean v4.24.0. There is no single version for the full benchmark.

## 8. Dataset construction

Select 500 valid, nontrivial theorems from 23 open-source Lean formal-methods repositories across compilers, semantics, type systems, frameworks, and applied verification. Ground-truth proofs and all recursively called lemmas must be hole-free; replacing the target proof with `by sorry` must leave the file compilable; trivial goals solvable solely by `simp`, `omega`, or `grind` are excluded; every theorem references at least one repository-local definition. Sampling balances repository category, proof-script length, and contextual-dependency count (Section 3.1).

![Repository-grounded task context](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0039-verisoftbench/figures/figure-3-p004.png)

## 9. Train/dev/test split

No train/dev split is defined. The 500 tasks form the full evaluation set. A separately engineered 100-task Aristotle-compatible subset changes the environment and exposes same-file helper lemmas, so its results are not directly comparable to the full set.

## 10. Contamination controls

Target proof bodies, subsequent same-file lemmas, and proof bodies of provided dependencies are withheld. Curated context is nonetheless derived from the ground-truth proof, so it is an oracle retrieval condition. The paper does not audit whether public repository proofs appeared in model training.

## 11. Method

General LLMs use a generation-check-repair loop: sample `k=8` proof candidates, compile each in the original project, then run up to `r=3` repairs with compiler errors, error-site code, and goal state. Goedel-Prover-V2 and Aristotle are evaluated as end-to-end systems with their own feedback loops (Sections 4.1-4.2).

![Generation-check-repair pipeline](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0039-verisoftbench/figures/fullpage-p005.png)

## 12. Agent state, actions, observations and tools

- **State:** target/context package, generated proof and invented lemmas, remaining repair budget.
- **Actions:** generate candidates, compile, inspect errors/goals, minimally repair code.
- **Observations:** Lean compiler result, error locations/messages, and current proof state.
- **Tools:** pre-built repository environments, Lean compiler, prompt packaging; specialized systems use their internal toolchains.

## 13. Retrieval component

Curated context is an oracle dependency closure extracted from the ground-truth proof, while full context is the repository-wide candidate pool. No learned retriever is evaluated. Context can exceed hundreds of thousands of tokens and one repository reaches hundreds of millions, requiring truncation (Table 2).

## 14. Verifier/compiler feedback

Every candidate is wrapped into the original file and compiled with a 300-second timeout. Failed candidates receive errors, error-location snippets, and goal state for up to three repairs. A task succeeds when any initial or repaired candidate verifies.

## 15. Memory

Only within-task candidate/error history is retained. There is no persistent cross-task patch memory, repository summary memory, or retrieval cache study.

## 16. Search/planning

General models do not perform explicit repository search; context is prepackaged. Planning is in natural-language reasoning and optional invented lemmas. Aristotle/Goedel internals are not decomposed. The benchmark therefore measures context packaging plus proving, not an adaptive retrieval agent.

## 17. Reward or selection signal

No training reward. Lean verification supplies binary candidate selection. The best of eight samples and three repairs defines task success, so the metric combines model sampling and feedback budget.

## 18. Baselines

GPT-5.2, Claude Opus 4.5, Gemini-3-Pro, Goedel-Prover-V2-32B, and Harmonic Aristotle. General models use `pass@8, r=3`; Goedel uses `pass@8, r=0`; Aristotle uses its own system pipeline on the 100-task subset.

## 19. Metrics

Proof success rate under curated/full context; average direct/transitive library/project dependencies; dependency nesting depth; Spearman correlation with success; cross-dataset tactic-use and branching profiles.

## 20. Main quantitative results

On the 500-task full benchmark (Table 3), curated/full-repository success is: Gemini 41.0/34.8%, Claude 31.2/23.2%, GPT-5.2 12.6/10.8%. Goedel scores 5.6% on 496 curated tasks and 0% on only 44 full-context tasks due its context limit. On the easier, incompatible 100-task Aristotle subset, Aristotle reaches 69% and Gemini 65% with same-file helpers available.

Average theorem dependencies are 2.31 direct / 11.19 transitive library items and 11.58 direct / 37.93 transitive project items (Table 4). Transitive dependency count correlates negatively with full-context success (`Spearman r=-0.359`, `p<0.001`); direct count is not significant.

## 21. Ablations

The key ablation is curated vs full repository context: every comparable general model drops, but the gaps (2-8 points) are smaller than context-size differences suggest. Figure 5 shows why: full context can reveal analogous proof patterns absent from oracle dependency closure. There is no retriever ablation, no matched truncation policy study, and the Aristotle subset changes multiple factors at once.

## 22. Cost and compute

The PDF reports `k=8`, `r=3`, and a 300-second compiler timeout, but not model temperature, seeds, total tokens, API cost, GPU hardware, concurrency, or wall-clock time. The public README says its Docker image is about 110 GB and takes roughly an hour to build, but that is current repository documentation, not a paper result.

## 23. Failure taxonomy

Core failures are wrong/missed project-local definitions, inability to connect multi-hop abstractions, context truncation/noise, malformed generated/invented lemmas, and repair exhaustion. Specialized Mathlib provers exhibit severe domain shift. Tactic-profile analysis shows VeriSoftBench successes use less automation (21% of tactics vs 51% on Verina) and more branching (67% vs 42%).

## 24. Semantic-faithfulness evaluation

Targets are fixed formal theorems, so success is mechanically verified. The benchmark does not evaluate whether repository specifications match informal intent. Ground-truth dependency closure can also leak proof-relevant selection without leaking proof text.

## 25. Code/data availability

The MIT-licensed evaluation repository is public at `utopia-group/VeriSoftBench`; audited HEAD on 2026-07-16 is `0c3d7931433bfa5dfa5c04259e6660cf62f178c8`. It includes 500-task JSONL, extraction/evaluation code, prompts, per-repository build configs, exact repository metadata, Dockerfile, and a Hugging Face dataset link. Source repositories retain their own licenses. The exact paper code revision is not named.

## 26. Reproduction difficulty

**High.** Data and environment metadata are public, but building 23 historical repositories is heavy; the Docker image is very large; proprietary model snapshots and unreported decoding are required; full contexts can be enormous; Aristotle is a closed external system.

## 27. Strongest contribution

A concrete repository-scale verification benchmark that quantifies project-local dependency structure and separates best-case oracle context from noisy full-repository context.

## 28. Strongest limitation

Curated context uses ground-truth proof dependencies, while full context relies on truncation rather than a controlled retriever. The evaluation therefore leaves the most interesting retrieval problem unmeasured.

## 29. Claims not supported by experiments

- Goedel's 0% full-context result covers only 44 tasks and cannot establish zero transfer over all 500.
- Aristotle's 69% is on an easier manually refactored subset with same-file helpers; it is not state of the art on the full benchmark.
- Transitive dependence correlates with failure but is not shown causal.
- Curated context improving results does not quantify achievable non-oracle retrieval quality.

## 30. Direct implication for my project

P07 must include repository-scale domain shift rather than only Mathlib. P05 can target retrieval/routing between local definitions, project lemmas, and Mathlib under a fixed token budget. P10 should use dependency depth as a stratification covariate and separate retrieval quality from prover quality.

## 31. Possible reusable implementation

Reuse the 23-repository build configs, proof-body elision, local-context packaging, dependency graphs, 300-second verifier, and task-level direct/transitive/depth metadata. Add a frozen retrieval corpus and evaluate BM25/dense/graph/oracle context at fixed token budgets.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | medium | Compiler repair exists, but only whole proof bodies are revised. |
| P02 Sketch2Lean-IR | low | No statement IR or autoformalization. |
| P03 LeanSpec-Critic | low | No semantic statement critic. |
| P04 ProvableForm | low | Fixed theorem statements. |
| P05 AdaRetrieve | high | Directly isolates oracle vs full repository context; learned routing remains open. |
| P06 PatchMem | medium | Within-task repair exists, but no persistent verified memory. |
| P07 DynAlignBench | critical adjacency | Strong repository-realism benchmark outside Mathlib. |
| P08 LemmaMiner | medium | Long dependency chains and invented lemmas are relevant, but no mining. |
| P09 RepoCoherence | high | Repository-local cross-file context is central, though no patch coherence metric. |
| P10 AgentEvalLean | high | Fixed repair budget and domain-shift evidence define a required agent slice. |

## 33. One experiment this paper makes necessary

On all 500 tasks, freeze the base model and compare no context, local-file only, BM25, dense, dependency-graph, budget-adaptive, full-truncated, and oracle-curated context under identical 32k/64k token caps, `k`, `r`, compiler calls, and wall-clock budget. Report retrieval recall of ground-truth dependencies, proof success, cost, and results by depth/category.

## 34. Questions or contradictions requiring cross-paper checking

1. Can SorryDB repository categories plus dependency depth explain which agent features from P0017 transfer?
2. Does a realistic retriever close any of the curated/full gap, or is reasoning the dominant bottleneck?
3. How many full-context tasks are truncated per model, and by what ordering?
4. Why does `pcf-lean` improve under full context in Table 5 while most repositories degrade?
5. Are ground-truth dependency closures stable to alternative human proofs?
6. Which exact model snapshots, temperatures, and paper code commit produced Table 3?
