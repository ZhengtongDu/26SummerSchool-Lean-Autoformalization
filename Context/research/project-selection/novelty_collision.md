# Novelty Collision Register

Last updated: 2026-07-16. This is a live decision artifact. Entries are added as soon as a collision is supported by an inspected primary paper; scores are updated at the prescribed two-batch checkpoints.

## NC-001: P01 BoundaryPatch overlaps M2F VeriRefine

- **Affected projects:** P01 (major), P09 (major), P06 (moderate).
- **Primary source:** P0033, *M2F: Automated Formalization of Mathematical Literature at Scale*, arXiv:2602.17016v1.
- **Inspected locations:** Section 3.2; Section 4.2; Figure 1; PDF pp. 3-5.
- **Existing contribution:** M2F already defines project/file-level verifier oracles, diagnostic-localized bounded patches, fixed-signature proof repair, and a strict accept/revert rule that commits a local edit only when verifier-certified objectives improve. It reports compute in verifier calls.
- **Collision:** The original P01 pitch, “compiler-feedback-conditioned local edit instead of full regeneration,” is not a sufficient novelty claim. M2F also weakens P09's generic project-coherence framing.
- **Remaining defensible gap:** A controlled representation study comparing raw-text rewrite, span-local text patch, TSyntax patch, and typed/metavariable edits under the same proposer and budget; or a cross-domain causal study of localization quality. This must compare directly with M2F-style localized VeriRefine.
- **Required killer baseline:** Reimplementation or faithful configuration of M2F-style local patch + accept/revert, not merely full regeneration.
- **Immediate decision:** P01 is **conditional/no-go in its current wording**. Do not launch the original pilot contract.
- **Confidence:** high for collision; medium for the remaining gap until the full M2F appendix and code are audited.

## NC-002: P03 LeanSpec-Critic is substantially occupied by BPF and DRIFTBench

- **Affected projects:** P03 (fatal as a standalone critic paper), P04 (moderate).
- **Primary source:** P0035, *The Faithfulness Gap: Certifying Semantic Equivalence Between Natural-Language and Formal Mathematical Statements*, arXiv:2606.16541v1.
- **Inspected locations:** Abstract; Sections 1, 4-7, 9-11; Figures 1 and 3-4; PDF pp. 1-8.
- **Existing contribution:** The paper introduces reference-free bidirectional provability fingerprints, counterfactual probes, a continuous equivalence score, adaptive probe budgets, faithfulness-guided decoding, and DRIFTBench with controlled Lean 4 drift labels.
- **Collision:** A LeanSpec embedding classifier that only improves drift-detection AUROC or reranks compilable statements is unlikely to clear novelty. It would also need to beat a mechanistically stronger prover-grounded critic, not only an LLM judge.
- **Remaining defensible gap:** Use LeanSpec only as a cheap routing or prefilter component in a cost/coverage cascade, and show downstream proof/repair gains under a fixed BPF/LLM-judge budget. P04 remains possible if the objective is prover-specific proofability after an independent faithfulness gate.
- **Required killer baseline:** BPF + counterfactual probe generation and its fixed-budget variants.
- **Immediate decision:** P03 is **no-go as a main project**; at most a component or cost ablation.
- **Confidence:** high for standalone-project collision; repository and DRIFTBench release claims still require separate verification.

## Pending Collisions

- P07 versus the actual scope and licensing of SorryDB, MathlibPR, VeriSoftBench, and the Signal-Coverage Matrix; Lean-GAP/BPF already create a high bar.
- P05 versus LeanSearch v2/DRIFT/TheoremGraph and any adaptive retrieval work in the latest six-month window.
- P06 versus repair-memory or version-aware patch retrieval work, including second-tier Lean Refactor.

## NC-003: P06 generic repair memory overlaps LeanMarathon's durable blueprint/Git memory

- **Affected projects:** P06 (major), P08 (moderate), P10 (moderate).
- **Primary source:** P0018, *LeanMarathon*, arXiv:2606.05400v1.
- **Inspected locations:** Sections 2.1-2.3; Section 3.4; Section 4.4-4.7; Appendix A.
- **Existing contribution:** Blueprint, PRs, issues, state/delivery files, frozen worktrees, and compaction recovery form a persistent cross-round memory. Refiners repeatedly reopen and restructure difficult nodes; Prim reuses the completed #1196 blueprint.
- **Collision:** “Store prior failed patches/repairs and reuse them” is not by itself novel. External durable memory and experience reuse already operate at research-project scale.
- **Remaining defensible gap:** A controlled learned retrieval/memory experiment with version-aware patch transfer, negative transfer detection, and a no-memory baseline under identical model/call budgets.
- **Immediate decision:** P06 is **no-go in generic form**; conditional only as a causal memory-transfer study.
- **Confidence:** high.

## NC-004: P07 broad semantic benchmark is occupied by Lean-GAP and DRIFTBench

- **Affected projects:** P07 (major), P03/P04 (secondary).
- **Primary sources:** P0028 Lean-GAP, Sections 3-5 and Appendix A; P0035 BPF/DRIFTBench, Sections 10-11.
- **Existing contribution:** Lean-GAP provides 430 two-person-reviewed graduate-algebra statements and detailed static/semantic failure categories. DRIFTBench claims controlled drift plus a 384-pair expert-labeled wild split.
- **Collision:** A new benchmark containing only synthetic perturbations, LLM-judge labels, or compilation outcomes is not novel enough.
- **Remaining defensible gap:** Release natural errors from multiple generators with exact source/toolchain hashes, disjoint calibration/test, expert adjudication, project consequences, and cost-matched baseline trajectories. This must also resolve licensing and dataset access.
- **Immediate decision:** P07 is **conditional/redefine**, not automatic go.
- **Confidence:** high on novelty bar; medium on DRIFTBench scope because its release was unavailable.

## NC-005: P09 generic repository coherence is covered by M2F and LeanMarathon

- **Affected projects:** P09 (fatal in broad form), P01/P10 (secondary).
- **Primary sources:** P0033 M2F, Sections 3-6; P0018 LeanMarathon, Sections 2-4.
- **Existing contribution:** M2F reports project buildability, imports/namespaces/dependencies, 241 files, and provenance. LeanMarathon reports CI-gated DAG evolution, frozen edit regions, and conflict-free parallel PRs.
- **Collision:** “Maintain a coherent Lean repository while agents edit it” is an existing system capability, not a paper contribution.
- **Remaining defensible gap:** A benchmark of library-evolution breakage, merge-safe agent causality, or semantic coherence beyond compilation, with matched simple baselines.
- **Immediate decision:** P09 is **no-go as originally phrased**.
- **Confidence:** high.

## NC-006: P10 cannot be another multi-agent role system

- **Affected projects:** P10.
- **Primary sources:** P0018 LeanMarathon, Tables 1-6; P0033 M2F, Tables 4 and 9-12.
- **Existing contribution:** Both papers specify rich verifier-in-loop architectures and cost/trajectory instrumentation; LeanMarathon already uses Blueprinter/Reviewer/Worker/Refiner.
- **Collision:** A new agent topology or a pass-rate-only comparison will be viewed as under-controlled replication.
- **Remaining defensible gap:** An explicit architecture-science benchmark with the same base model, tokens, compiler calls, wall time, temperature/retry policy, paired targets, full trajectories, single-agent iterative baseline, and no-memory/no-retrieval/no-reviewer/cheap-automation ablations.
- **Immediate decision:** P10 remains **go only after reframing as causal evaluation**, not a system paper.
- **Confidence:** high.

## NC-007: FormalRx closes the remaining standalone P03 critic space

- **Affected projects:** P03 (fatal), P07 (major), P04/P10 (required baseline).
- **Primary source:** P0041, *FormalRx: Rectify and eXamine Semantic Failures in Autoformalization*, arXiv:2607.04655v1, 6 July 2026.
- **Inspected locations:** Sections 3-6; Figures 1-3; Tables 3, 8, 9, 14, 16; Appendix H.
- **Existing contribution:** SCI provides 28 error categories plus verdict, category, location, and corrected statement. FormalRx-Test and a Qwen3-8B model connect diagnosis to self-refinement; structured feedback reaches 49% accumulated Pass@8 versus 44% for binary LeanScorer.
- **Collision:** A LeanSpec-based verdict/critic, even if cheaper, is not a sufficient standalone contribution. It would be a weaker slice of FormalRx/BPF unless it changes downstream proofability or resource use under a matched contract.
- **Remaining defensible gap:** Source-group/natural-error benchmark, formally or expert-certified correction, and cost-matched cascade (cheap retrieval -> FormalRx/BPF -> verifier -> human) with leakage controls.
- **Immediate decision:** P03 is **stop**. P07 must include a source-group split and FormalRx-style labels; P10 must include structured-feedback ablations.
- **Confidence:** high.

## NC-008: P05 must beat symbolic and graph premise baselines

- **Affected projects:** P05 (major), P08/P10 (moderate).
- **Primary sources:** P0026 *Premise Selection for a Lean Hammer*, Sections 3-5 and Tables 3-7; P0027 *Combining Textual and Structural Information for Premise Selection in Lean*, Sections 3-5 and Appendix A.
- **Existing contribution:** P0026 combines learned accessible-premise selection with Aesop, Lean-auto, Zipperposition and Duper, reaching accumulated full/cumulative proof rates 38.2%/39.6% against a 41.0%/43.0% ground-truth-premise ceiling. P0027 reports random-split R@10 50.04% (50.33% with EMA) versus ReProver 39.60%.
- **Collision:** “Use structure to improve premise retrieval” or “use a stronger retriever” is not enough. P0027's own graph ablation shows some graph removals improve metrics, and neither paper measures a verifier-aware router.
- **Remaining defensible gap:** matched text/graph/objective controls plus an adaptive policy over local/global/graph/abstain actions, evaluated by downstream proof success and cost on novel/time/repository splits.
- **Required baselines:** LeanDojo/ReProver, LeanSearch v2, LeanHammer/MePo, P0027 text-only and graph variants, no retrieval and cheap tactics.
- **Immediate decision:** P05 remains **conditional go** only under the adaptive, cost-aware framing; a fixed retriever pilot is insufficient.
- **Confidence:** high.

## NC-009: P06 version-aware memory remains unresolved, not generically novel

- **Affected projects:** P06 (major), P09 (moderate).
- **Primary source:** P0014, *Lean Refactor: Multi-Objective Controllable Proof Optimization via Agentic Strategy Search*, arXiv:2605.20244v1, Sections 3-4 and Appendices B-C.
- **Collision:** A generic replay store may duplicate version-aware refactoring strategy retrieval and LeanMarathon/M2F persistent artifacts.
- **Remaining defensible gap:** verified patch preconditions/postconditions, source/version hashes, negative-transfer detection and cross-task replay under matched storage/retrieval budgets.
- **Immediate decision:** keep P06 as a P10/P05 factor until P0014 full read is completed.
- **Inspected locations:** Figure 4; Tables 1-5; Appendix B; Appendix C.
- **Existing contribution:** a 9,237-entry strategy bank with version compatibility and compilation-cost metadata, objective-conditioned retrieval/reranking and a compiler-gated planner/refactorer/debugger loop. The paper reports cosine-only compile-cost failures and version-filtered gains, although its central bank/checkpoint artifact is not linked in v1.
- **Collision:** generic “store verified repairs and retrieve them by similarity” is already a close description of this system plus LeanMarathon/M2F memory.
- **Remaining defensible gap:** verified patch preconditions/postconditions, source/version hashes, negative-transfer detection and cross-task replay under matched storage/retrieval budgets; P0014's joint cluster metadata and missing release make this a reproducibility/causal gap rather than an unoccupied concept.
- **Immediate decision:** P06 remains **no-go as a generic memory system** and may be a factor only after the P05/P10 contract includes P0014-style objective/version controls.
- **Confidence:** high for the collision; medium for any claim about the promised release because no URL/hash was available in v1.
