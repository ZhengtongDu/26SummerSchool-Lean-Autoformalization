# P0033 - M2F

> Evidence boundary: paper claims come from arXiv:2602.17016v1. M2F, ReasBook, and the three generated artifact repositories were audited separately at pinned public commits on 2026-07-16.

## 1. Citation and version

Zichen Wang, Wanli Ma, Zhenyu Ming, Gong Zhang, Kun Yuan, and Zaiwen Wen. *M2F: Automated Formalization of Mathematical Literature at Scale*. arXiv:2602.17016v1 [cs.AI], 19 February 2026.

## 2. Publication status

ArXiv preprint; no accepted venue is stated in the inspected version.

## 3. Problem definition

Given a long-form LaTeX/PDF source, compile it into a Lean project whose files and imports elaborate end-to-end, while preserving span-level provenance. Then, holding statement signatures fixed, repair proof holes. The paper frames this as knowledge compilation under a fixed environment `E` (Sections 3.1-3.2).

## 4. Why the problem matters

Snippet provers assume a buildable project and correct statements. At textbook/paper scale, imports, namespaces, dependencies, file size, and accumulated local repairs are the dominant bottlenecks. A project-level artifact is more useful than a bag of isolated proofs and permits source audit.

## 5. Inputs and outputs

- Input: long-form document normalized into ordered JSON items with source spans and inferred dependencies; optionally a source proof/reference answer.
- Output: Stage 1 buildable Lean project `P1`, provenance map `pi`, then Stage 2 project `P2` with fewer/no `sorry` holes.

## 6. Formalization granularity

Project/file/declaration level. Stage 1 inserts theorem/lemma/definition skeletons; Stage 2 edits proof bodies and optional local helpers without changing existing signatures. This is substantially coarser than isolated statement critics.

## 7. Lean/Mathlib version

The paper fixes Lean `leanprover/lean4:v4.26.0-rc2`, but does not print a Mathlib commit in the main environment table. The public ReasBook source at audited commit `7aee054d...` has Lean `v4.26.0` and Mathlib revision `2df2f015...` in `lake-manifest.json`, while generated runs in the paper's linked artifact repositories use Lean 4.28.0/Mathlib `8f9d9cff...` and Lean 4.30.0-rc2/Mathlib `5450b53e...`. These are separate artifact revisions and must not be conflated with the paper environment.

## 8. Dataset construction

Three long-form corpora: Real Analysis (312 pages, 416 blocks), Convex Analysis Sections 1-15 (140 pages, 560 blocks), and a research paper (27 pages, 67 blocks). PDF/LaTeX preprocessing yields provenance-carrying JSON. FATE-H supplies 100 already formal statements for matched proof repair (Tables 1-2).

## 9. Train/dev/test split

No learned train/dev/test split is used. Long-form sources are end-to-end runs; Stage 2 uses all 875 audited holes (339+499+37). FATE-H is a 100-problem benchmark, with no independent calibration split reported.

## 10. Contamination controls

For Stage 2, every theorem/lemma statement is compared by a domain expert with its provenance-linked source span; statements failing quantifier, hypothesis, conclusion, or typeclass checks are excluded (Appendix A.3). There is no model-pretraining contamination audit, source de-duplication report, or independent reviewer count beyond this gate.

## 11. Method

M2F has two stages under VeriRefine. Stage 1 emits declaration skeletons, infers/refines a dependency order, and uses bounded localized patches until file/project errors fall to zero while allowing proof placeholders. Stage 2 freezes signatures, plans proofs, proposes local proof patches, replans after failures, and accepts only strict objective improvements. The accept/revert order is lexicographic: error count first, then localized errors (Stage 1) or remaining holes (Stage 2) (Section 4.2).

## 12. Agent state, actions, observations and tools

State is the Lean project, target JSON item, current file range, diagnostics, goal/context, proof plan, and provenance map. Actions include GenSkeleton, RepairPatch, FixCompileError, Plan/Replan, ProposeProofPatch, and optional SplitIfLargeAndResolve (Section 4.3). Observations are range-annotated Lean diagnostics and goal states. Codex CLI and an LSP-based MCP server provide model/tool interaction.

## 13. Retrieval component

No standalone retrieval baseline or retrieval module is evaluated. The system may use LSP queries and auxiliary context/reference proof text, but premise/library retrieval is not isolated as a component.

## 14. Verifier/compiler feedback

Verifier feedback is the central governance mechanism. `VerifyFile_E` and `VerifyProj_E` return diagnostics; patches are committed only if the lexicographic objective strictly improves. This monotonic accept/revert rule prevents regressions but can reject a semantically useful patch that temporarily increases errors.

## 15. Memory

Persistent memory is externalized in the project files, JSON ordering, provenance map, proof plans, logs, and optional lemma map. No neural episodic memory is claimed. The public instrumentation schema stores per-call logs, diffs, metrics, and token backfills (Appendix D).

## 16. Search/planning

Stage 1 follows ordered JSON items/dependency schedule with at most `K=3` verify-repair attempts per block. Stage 2 uses proof planner/executor/repair with `R=10`, `C=21`, dynamic replanning, and optional file splitting. The DAG is not a generic multi-agent parallel search; scheduling is mostly deterministic and target order is external to acceptance.

## 17. Reward or selection signal

Strict lexicographic verifier objective: reduce error count, then local errors or proof-hole count. Successful patches are accepted; all other patches revert. PSR and project buildability are evaluation outcomes, not learned rewards.

## 18. Baselines

For Stage 2 ablations: one-shot, diagnostics-only, no-replanning, and full M2F. FATE-H comparison: Seed-Prover 1.0 (35), Seed-Prover 1.5 (80), M2F fully automatic (96), +31 declaration lemma map (97), with human assistance (100). No same-model single-agent iterative baseline with matched calls is reported.

## 19. Metrics

Stage 1: statement compilation success (SCC), average repair rounds (ARR), project buildability (PB). Stage 2: proof success rate (PSR). Cost: VerifyFile calls, model oracle calls, total tokens, tokens/solved, and optional fractional verifier-equivalent cost (Appendix C).

## 20. Main quantitative results

Table 2: 241 files, 4,116 declarations, 153,853 LoC from 479 pages; 875/875 matched audited holes closed, PSR 100% on all three long-form corpora. Table 3: SCC/PB 100% and ARR 0.42 (Real Analysis), 0.08 (Convex), 0.20 (Paper). Table 5: FATE-H PSR 96% fully automatic, 97% with a 31-declaration lemma map, versus Seed-Prover 1.5 at 80%.

## 21. Ablations

Table 4 on one fixed file per corpus: one-shot PSR `45.45/63.94/46.15` (Real/Convex/Paper), diagnostics-only `100/95.45/13.85`, no replanning `100/90.91/46.97`, full `100/100/100`. The paper explicitly notes routine Real Analysis saturation and sensitivity of the Paper slice. This is not a full-corpus causal ablation.

## 22. Cost and compute

Tables 9-11 separate verifier calls, model-oracle calls, and tokens. Stage 1 verifier/oracle/tokens are Real `592/592/20.429M`, Convex `605/605/28.421M`, Paper `81/81/2.875M`. Stage 2 values are Real `628/1,263/140.041M`, Convex `1,065/2,001/307.966M`, Paper `77/148/16.362M`, FATE-H auto `283/339/44.178M`, and FATE-H lemma-map `368/479/53.766M`. LSP/MCP queries and provider-side pricing are excluded. This is a large, expensive system, not a 72-hour cheap baseline without downscaling.

## 23. Failure taxonomy

Stage 1: import/namespace/dependency errors, missing declarations, oversized files, and localized compiler diagnostics. Stage 2: failed proof patches, stale plans, lost context, and missing lemmas. FATE-H has one inconsistent benchmark statement and two remaining unsolved instances; one is rescued by the lemma map. The paper also warns that verifier feedback can reveal statement errors missed by LLM checks.

## 24. Semantic-faithfulness evaluation

The provenance-linked expert audit is a meaningful gate for statements entering Stage 2, checking quantifiers, hypotheses, conclusion, and typeclass/domain constraints. It is not a blind, independently sampled semantic test: failed statements are excluded. There is no human audit report with item counts, inter-rater agreement, or independent natural-language outcome metric. Proof success therefore does not imply source faithfulness for the excluded/unedited population.

## 25. Code/data availability

The paper links `optsuite/M2F` and `optsuite/ReasBook`. At M2F commit `bd0826bf...`, the repository contains README, figures, examples, and sample JSON/Lean, but no runnable orchestrator, prompts/configs, experiment logs, FATE harness, or environment lock. `optsuite/ReasBook` redirects to `optpku/ReasBook`; the latter at `7aee054d...` is a substantial Apache-2.0 Lean project with toolchain/manifest and generated content. The generated artifact repos `YuanheZ/ErdosGraham` and `YuanheZ/Prim` are separately pinned and have no license in the audited trees. Public artifacts are therefore useful but not sufficient to reproduce the agent run.

## 26. Reproduction difficulty

Very high. The missing agent implementation/model prompts, exact mathlib revision for every run, source preprocessing, audit ledger, and huge token budget prevent direct replay. Building the public ReasBook artifacts is a separate task and does not reproduce M2F's trajectory.

## 27. Strongest contribution

The project-level contract and VeriRefine accept/revert primitive make compilation progress measurable and auditable across files, and the authors release a sizable generated Lean artifact rather than only isolated proof snippets.

## 28. Strongest limitation

The headline gains combine a custom agent, unequal external baselines, reference proofs/lemma maps, and very large budgets; the paper does not isolate whether the improvement comes from architecture, model strength, retries, or budget.

## 29. Claims not supported by experiments

- “First” project-scale agent is a broad priority claim not established by an exhaustive comparison.
- 100% matched-statement PSR on selected audited holes does not imply 100% source-level formalization correctness.
- FATE-H 96% versus Seed-Prover 80% is not a matched-budget or matched-tool comparison.
- Public repository availability does not equal reproducible system availability.

## 30. Direct implication for my project

M2F makes P01's generic compiler-feedback repair claim non-novel. Any BoundaryPatch pilot must target a representation-level or semantic-faithfulness question that M2F does not answer, and must compare against a stripped-down VeriRefine baseline. M2F's provenance and logs are highly reusable for P09/P10 evaluation contracts, but its scale is unsuitable as the first 72-hour implementation.

## 31. Possible reusable implementation

Implement the small VeriRefine core: immutable file snapshot, `VerifyFile`, localized diagnostic count, lexicographic accept/revert, bounded retries, and per-trajectory JSON logging. Use Lean-GAP or a 20-50 item subset first; preserve source spans and exact toolchain pins.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | critical | VeriRefine is directly compiler-feedback local patching at project scale. |
| P02 Sketch2Lean-IR | medium | M2F uses ordered JSON/dependency skeletons but not an AST/sketch causal study. |
| P03 LeanSpec-Critic | medium | Provenance audit is a semantic gate, but no learned critic. |
| P04 ProvableForm | high | M2F already combines statement/proof stages with verifier gating. |
| P05 AdaRetrieve | medium | Dependency ordering/context is adjacent, retrieval is not isolated. |
| P06 PatchMem | high | Project/log/provenance memory is a close systems precedent. |
| P07 DynAlignBench | medium | Audit gate supplies methodology, not an open benchmark of natural drift. |
| P08 LemmaMiner | medium | Lemma map and dependency scheduling are neighboring ingredients. |
| P09 RepoCoherence | high | End-to-end project buildability is the central M2F outcome. |
| P10 AgentEvalLean | critical | Detailed verifier/oracle/token trajectory contract is already present. |

## 33. One experiment this paper makes necessary

Reimplement VeriRefine on a fixed Lean-GAP slice with the same base model and matched budgets. Compare one-shot, single-agent iterative, diagnostics-only, localized lexicographic repair, and M2F-style replan; report pass rate, semantic faithfulness, compiler calls, tokens, wall time, and trajectory failures. This is the minimum evidence before claiming an architecture improvement.

## 34. Questions or contradictions requiring cross-paper checking

1. Can the M2F public artifact be built under the exact paper environment, rather than its later v4.28/v4.30 toolchains?
2. How many statements were excluded by the provenance audit, and what were their drift labels?
3. Does a same-model single-agent loop match M2F under fixed verifier/token budgets?
4. Are FATE-H's 100 statements all semantically valid, given the discovered inconsistent item?
5. Can P0018 LeanMarathon's multi-agent blueprint improve M2F on the same project task at lower budget?
6. Which fraction of M2F's gain comes from goal/context LSP queries excluded from oracle accounting?
