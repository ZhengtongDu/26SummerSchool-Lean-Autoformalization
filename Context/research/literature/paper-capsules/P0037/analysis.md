# P0037 - DRIFT: Decompose, Retrieve, Illustrate, then Formalize Theorems

> Evidence basis: arXiv:2510.10815v4 / ICLR 2026 PDF, downloaded and visually audited on 2026-07-16. PDF SHA-256: `cb102b0ce137f8cbc58e78b4fd3d46ff99c97f2c8daf8592f0b207248ab0ebb3`.

## Personal assessment

DRIFT is the closest batch paper to adaptive retrieval for statement autoformalization. Its most important result is conditional rather than uniformly positive: decomposition substantially improves premise F1, but the more diverse context can hurt unless illustrative theorems show how to use it; on low-dependency MiniF2F, retrieval often distracts. That evidence directly motivates a router that predicts when retrieval is worth its context and cost.

## 1. Citation and version

Meiru Zhang, Philipp Borchert, Milan Gritta, and Gerasimos Lampouras. *DRIFT: Decompose, Retrieve, Illustrate, then Formalize Theorems*. arXiv:2510.10815v4 [cs.AI], 6 April 2026. The inspected PDF is labeled “Published as a conference paper at ICLR 2026.”

## 2. Publication status

Peer-reviewed conference paper at ICLR 2026, with arXiv v4 as the inspected version.

## 3. Problem definition

Given an informal mathematical statement, generate a Lean 4 theorem statement that both typechecks and is semantically equivalent. The retrieval subproblem is **dependency retrieval**: recover the low-level formal objects/definitions needed for the statement. DRIFT changes a monolithic query into concept-level subqueries, retrieves one premise per subquery, adds demonstrations of premise usage, and then formalizes the original statement.

## 4. Why the problem matters

Informal theorem statements contain several concepts and often lack direct names for Lean definitions. A single dense vector can over-focus on the salient concept and lose dependencies. Even a correct definition is insufficient context because it does not demonstrate its Lean syntax or use. These two gaps explain why prior dependency RAG remains far below an oracle (Introduction and Section 3).

## 5. Inputs and outputs

- **Decompose:** informal statement $IF$ -> a variable-size set $Q=\{(q_i,\hat l_i)\}$ of natural-language concept descriptions plus predicted formal anchors.
- **Retrieve:** each subquery -> top-1 formal object; deduplicated union $R_{DRIFT}$.
- **Illustrate:** retrieved premise set plus budget $m$ -> at most three theorems that cover the premises and resemble the source statement.
- **Formalize:** instruction + premises + illustrative informal/formal pairs + original statement -> candidate Lean theorem statement.

## 6. Formalization granularity

Single theorem-statement autoformalization, not proof generation. Retrieved units are individual formal objects/definitions; illustrative units are complete theorem-statement pairs. The method does not generate or verify proof bodies for the target theorem.

## 7. Lean/Mathlib version

Retriever training uses Mathlib 4.7.0. ProofNet and MiniF2F-test evaluation use Lean 4.18.0; ConNF uses Lean 4.7.0 to match its pinned library. The paper argues version adaptation can be done by re-indexing, but cross-version robustness is not independently measured.

## 8. Dataset construction

ProofNet has 374 undergraduate-textbook theorems, average 3.39 dependencies, over a 243k-object Mathlib corpus (139k theorems). MiniF2F-test has 224 Olympiad statements after removing 20 duplicates/noncompiling examples, average 0.43 dependencies. ConNF contains 961 research-level theorems from a distinct 1,348-object library and averages 3.92 dependencies; it is out-of-distribution for the Mathlib-trained retriever.

## 9. Train/dev/test split

The BGE-M3 retriever is trained only on informalized Mathlib 4.7 data using Jixia-extracted dependencies. ProofNet/MiniF2F are in/self-contained evaluation sets; ConNF is isolated from retriever training. Five Putnam problems are used as few-shot decomposition demonstrations. No held-out decomposition development set is reported, and frontier formalizers are not trained in this work.

## 10. Contamination controls

ConNF's formal objects are absent from retriever training and the authors report no indication of contamination in zero-shot results, but explicitly say closed-model training data prevent conclusive validation. Model knowledge cutoffs are listed, not audited. Removing duplicates and noncompiling MiniF2F examples controls benchmark validity, not pretraining leakage.

## 11. Method

The decomposer is a prompted frontier LLM with five human-verified Putnam examples. A BGE-M3 encoder, fine-tuned by contrastive learning on Mathlib dependencies, embeds subqueries and declarations; DRIFT takes one nearest declaration per subquery. Illustrate greedily chooses up to $m=3$ theorems that maximize uncovered-premise gain, with semantic similarity to the source as ordering/tie-break. The formalizer receives instruction, retrieved declarations/source code, illustrative informal/formal pairs, and the original statement in that order (Sections 3.1-3.4).

## 12. Agent state, actions, observations and tools

DRIFT is a fixed four-stage pipeline, not an iterative agent. State is the informal statement, decomposed subqueries, retrieved declarations, and selected illustrations. Actions are generate subqueries, nearest-neighbor search, greedy coverage selection, and one-shot statement generation. There is no compiler-feedback repair loop, tool-selection policy, or persistent trajectory.

## 13. Retrieval component

The retriever is BGE-M3 trained on informal-statement/dependency positives, random negatives, and a 243k-object Mathlib corpus. The baseline queries with the full informal statement and returns top-5; DRIFT emits 5.21-6.42 subqueries on average and unions top-1 from each. For ConNF, the same trained encoder indexes the unseen `con-nf` library without task-specific training.

## 14. Verifier/compiler feedback

Lean typechecking is used only as an evaluation metric, not feedback to the formalizer. BEq+ deterministically attempts bidirectional transformations/proofs between prediction and reference. The paper explicitly proposes future compiler-feedback agents, so verifier-aware routing is outside the implemented method.

## 15. Memory

No memory beyond offline declaration embeddings and the current prompt context. Illustrative theorems are selected from the active library per example; successful prior formalizations are not stored or replayed.

## 16. Search/planning

The decomposer performs variable-width concept planning. Retrieval itself is independent top-1 nearest-neighbor search per subquery; illustration is a greedy set-cover-like procedure. There is no search over alternative decompositions, stopping policy based on verifier state, or learned retrieval budget.

## 17. Reward or selection signal

Retriever training uses a normalized contrastive objective. Inference ranks by cosine similarity; illustration selects maximum marginal premise coverage. Formal outputs are evaluated after generation by typecheck and BEq+, not selected online. Pass@10 samples ten candidates with seeds 42-51.

## 18. Baselines

Autoformalization compares zero-shot/no retrieval, DPR from RAutoformalizer (top-5 monolithic query), imperfect `oracle*` ground-truth dependencies, and DRIFT. Intrinsic retrieval compares the same BGE-M3 encoder with full-query versus decomposed queries. Formalizers are GPT-4.1, DeepSeek-V3.1, Claude-Opus-4 (pass@1 appendix), and Goedel-V2-8B; GPT-4.1 supplies decomposition for Goedel.

## 19. Metrics

Dependency retrieval uses precision, recall, and F1 against `oracle*` premise sets. Statement generation uses Typecheck (TC) and BEq+ at pass@1/pass@10. BEq+ is a deterministic bidirectional proof-based proxy and is reported by prior work to correlate strongly with human judgments, but it remains reference-dependent and does not capture style/structure.

## 20. Main quantitative results

Table 1 intrinsic F1: full-query baselines are 13.77 ProofNet, 0.66 MiniF2F, 28.17 ConNF. Best DRIFT decomposers reach 27.68, 3.83, and 36.88; average absolute gains are +13.34, +2.08, +7.74 points. Illustrate covers `74.59 +/- 4.80%` of retrieved premises with at most three theorem examples. Table 2: GPT-4.1 DRIFT reaches ProofNet BEq+@1/@10 `17.38/21.93` versus zero-shot `9.36/13.37`; ConNF `54.84/62.33` versus `4.47/6.76`. DeepSeek-V3.1 ConNF DRIFT is `46.72/54.21` versus zero-shot `8.12/11.03`. MiniF2F gains are small or negative: GPT-4.1 BEq+@10 29.02 versus zero-shot 28.12 and DPR 32.14.

![DRIFT pipeline](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0037-drift/figures/figure-1-p002.png)

## 21. Ablations

Table 3 shows synergy: on ConNF GPT-4.1, full DRIFT TC/BEq+@1 is `65.76/54.84`; without Illustrate `45.47/35.90`; without Decompose `59.63/46.72`; no retrieval `7.28/4.47`. DeepSeek shows the same pattern. On MiniF2F, removing context can improve typecheck and sometimes BEq+, confirming retrieval noise. The paper's Oracle Ensemble selects the best zero-shot/DRIFT output per item and exposes an adaptive upper bound, but no learned gate is implemented.

## 22. Cost and compute

BGE-M3 fine-tuning uses four 32GB GPUs, one epoch, per-device train batch 32, learning rate `5e-6`, warmup 0.1, weight decay 0.01, 1,024 query/passage limits, group size 4, and AdamW. Frontier generation uses temperature 0.7; Goedel uses max 16k and top-p 0.95. Pass@1 seed is 42 and pass@10 seeds 42-51. Exact wall time, token count, API dollars, and full hardware/runtime for frontier models are not reported; Claude pass@10 is omitted for cost.

## 23. Failure taxonomy

The paper identifies over-complication from retrieval noise, variable naming inconsistencies, and formalization-style mismatch. On MiniF2F, 23 cases across 672 outputs have zero-shot succeed while DRIFT fails; 12 of those typecheck but fail BEq+. It also observes force-fitting retrieved premises, homogeneous-versus-diverse noise effects, hallucinated dependencies in specialized models, and syntax-valid but semantically wrong outputs.

![DRIFT failure analysis](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0037-drift/verified/failures-p020-verified-20260716.png)

## 24. Semantic-faithfulness evaluation

BEq+ separates typechecking from semantic equivalence and is the right metric choice for this task. Nevertheless, it compares to one reference and may miss equivalent statements outside its tactic closure or penalize stylistic alternatives. Table 2 itself shows why TC cannot stand alone: Goedel ConNF can have high TC@10 while much lower BEq+.

## 25. Code/data availability

The paper links code/models at `https://github.com/Formal-Math-Reasoning/DRIFT` and `https://huggingface.co/Formal-Math-Reasoning/DRIFT-dpr-mathlib`, and states that curated artifacts and fine-tuned models are released. Exact experiment commit and closed-model API snapshots are not embedded in the PDF.

## 26. Reproduction difficulty

Medium-high. Retriever training settings, prompts, seeds, versions, and benchmark counts are unusually explicit; BGE-M3 and the retriever model are open. Exact tables still require proprietary frontier models, closed training-data assumptions, historical Lean/Mathlib environments, and BEq+ tooling. The four-stage prompt/context formatting must match closely.

## 27. Strongest contribution

The strongest result is not decomposition alone but the demonstrated interaction: concept-level retrieval raises dependency recall, while illustrative usage examples make the diverse premise set usable. This distinguishes “retrieve the right symbol” from “show how Lean expects it to be used.”

## 28. Strongest limitation

The pipeline has no decision policy for whether, how much, or when to retrieve. Low-dependency MiniF2F demonstrates that fixed retrieval can harm; the current method supplies evidence for an adaptive router without implementing one.

## 29. Claims not supported by experiments

- Language agnosticism is a design property; only Lean 4 is evaluated.
- Model agnosticism is limited: frontier decomposers are similar, but formalizer behavior differs sharply and Goedel cannot follow decomposition instructions.
- ConNF “strict OOD” cannot be conclusively guaranteed for closed frontier models.
- BEq+ reliability does not establish stylistic/structural quality or complete semantic equivalence.

## 30. Direct implication for my project

P05 should use DRIFT's per-item retrieval-benefit heterogeneity as the routing target: query complexity, dependency count, retrieval confidence/diversity, and compiler/BEq signals should decide no retrieval versus premise-only versus premise+illustration. P04 must include BEq+ or stronger semantic checks when selecting provable statements.

## 31. Possible reusable implementation

Reuse concept-plus-formal-anchor query format, dynamic one-per-subquery budget, greedy illustrative theorem selector, ConNF OOD index, and the no-Illustrate/no-Decompose/no-retrieval matrix. Add an explicit gate, matched context-token budget, compiler-feedback revision, and per-item failure labels.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | low | No compiler-guided proof repair. |
| P02 Sketch2Lean-IR | medium-high | Structured decomposition precedes formalization, but it is free-text rather than typed IR. |
| P03 LeanSpec-Critic | medium | Uses BEq+ semantic evaluation, not a learned critic. |
| P04 ProvableForm | high | Retrieval changes statement correctness and exposes adaptive upper bound. |
| P05 AdaRetrieve | **high** | Direct decompose/retrieve/illustrate comparator and motivation for gating. |
| P06 PatchMem | low | No persistent memory. |
| P07 DynAlignBench | medium | Provides OOD and retrieval-harm failure cases. |
| P08 LemmaMiner | medium | Dependency sets could expose missing formal objects. |
| P09 RepoCoherence | low | Single statements only. |
| P10 AgentEvalLean | medium | Fixed pipeline, but its suggested compiler-feedback agent is not built. |

## 33. One experiment this paper makes necessary

Train a budget-aware gate on features available before generation (statement complexity, subquery count, retriever margin, premise diversity, illustration coverage) to choose zero-shot, premise-only, or premise+illustration. Evaluate on ProofNet/MiniF2F/ConNF with equal total prompt tokens and generation samples; report TC, BEq+, dollars, latency, and oracle regret. Then add compiler-feedback features to test whether post-failure routing beats static gating.

## 34. Questions or contradictions requiring cross-paper checking

1. Can LeanSearch v2's sketch judge provide a reliable retrieval gate for DRIFT-style statement formalization?
2. Does TheoremGraph supply better illustrations or graph neighbors than dependency-only BGE retrieval at a matched context budget?
3. How much of ConNF gain is retrieval versus exemplar syntax transfer from Illustrate?
4. Do BEq+ and human experts agree on DRIFT's 12 typecheck-but-wrong MiniF2F failures?
5. Does an error-conditioned second retrieval recover failures more cheaply than ten independent samples?

