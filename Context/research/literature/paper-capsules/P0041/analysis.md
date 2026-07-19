# P0041 - FormalRx

> Concurrent-work upgrade: this paper was not in the original queue. It was promoted to a full `read-paper` analysis because it materially changes P03/P04 novelty. Paper claims come from arXiv:2607.04655v1; project/Hugging Face assets were separately audited on 2026-07-16.

## 1. Citation and version

Haocheng Wang, Baiyu Huang, Yingjia Wan, Xiao Zhu, Xiaoyang Liu, Yinya Huang, and Zhijiang Guo. *FormalRx: Rectify and eXamine Semantic Failures in Autoformalization*. arXiv:2607.04655v1 [cs.CL], 6 July 2026.

## 2. Publication status

The arXiv record says accepted at the 43rd International Conference on Machine Learning (ICML 2026).

## 3. Problem definition

Given an NL mathematical statement and candidate Lean statement, produce four linked outputs: aligned/misaligned verdict, one of 28 SCI error categories, the minimal faulty code location, and a corrected Lean statement (Section 4.1, Table 2). This explicitly goes beyond scalar/binary alignment evaluation.

## 4. Why the problem matters

A verdict cannot tell a formalizer what changed or how to repair it. Fine-grained, localized feedback could support human debugging, supervised learning, and targeted self-refinement (Introduction, Figure 1).

## 5. Inputs and outputs

Input is `(S,F)`: natural-language statement and formal candidate plus required Lean header. Output is a structured diagnostic sequence containing verdict, category, location, and complete corrected statement (Table 2; Appendix J.1).

## 6. Formalization granularity

Single theorem/definition statements. Categories include premises, conclusion, auxiliary construction, mathematical objects, quantifiers, constraints, and Lean-specific implementation semantics. It does not evaluate proof bodies or project coherence.

## 7. Lean/Mathlib version

Section 4.2 says all seed data are unified to Lean `v4.24.0` and checked with Lean REPL. An exact Mathlib commit is not reported. Appendix E.2 notes Kimina's default Mathlib import causes redefinition errors for extracted Mathlib statements, so those are checked directly with REPL.

## 8. Dataset construction

The authors manually inspect about 2,000 errors to form SCI, then collect 17,825 aligned seeds: 7,479 from datasets/benchmarks and 10,346 from Mathlib (Sections 3.2 and 4.2; Table 11). An LLM injects category-specific errors and diagnostic metadata. Lean compilation retains 56,673/70,832 candidates (Table 12); an LLM validates/re-tags them, retaining 52,521 negatives. Positives plus negatives total 70,346 (Table 14).

## 9. Train/dev/test split

Appendix E.4 says all samples are randomly shuffled and split 8:1:1: train 56,287, validation 7,029, test 7,030. It does not say that a seed and all of its generated variants stay in one split. Therefore near-duplicate/same-source leakage across splits is a serious unresolved risk.

## 10. Contamination controls

MiniF2F and ProofNet are excluded as noisy/widely used seeds; ConsistencyCheck is reserved for OOD evaluation (Section 4.2, Figure 3). This is useful, but no pretraining contamination audit or group-aware split is reported. Mathlib supplies most seeds, increasing style familiarity.

## 11. Method

SCI partitions errors into Semantic, Constraint, and Implementation dimensions with specific categories and low-priority location catch-alls (Section 3, Figure 2). FormalRx-8B is trained with causal cross-entropy to emit all four fields. Progressive training introduces tasks while replaying prior ones to prevent output-format forgetting (Section 5; Appendix B.3, Table 8).

## 12. Agent state, actions, observations and tools

The main evaluator is not an agent: one model forward generation emits a structured diagnosis. Data generation uses an LLM synthesizer, Lean REPL, and an LLM validator/re-tagger. Appendix H wraps FormalRx in iterative self-refinement: select misaligned candidates, provide structured feedback to a formalizer, regenerate, and retain best verified candidates.

## 13. Retrieval component

None. No theorem retrieval, premise selection, or memory retrieval is evaluated.

## 14. Verifier/compiler feedback

Lean compilation filters syntactically invalid injected negatives, isolating semantic errors. FormalRx feedback itself is learned, not formally verified. In downstream refinement, DeepSeek verifies candidate correctness while FormalRx supplies diagnosis; verifier noise can cause Round-3 regressions (Appendix H.3).

## 15. Memory

Progressive training replays earlier diagnostic tasks. In inference, accumulated Pass@8 retains the best candidate across rounds, but there is no cross-example or patch memory.

## 16. Search/planning

No search in the core model. Appendix H performs three refinement rounds over predicted-misaligned subsets with eight candidates/problem. The paper does not report an explicit planner or fixed token/compiler budget comparable to agent baselines.

## 17. Reward or selection signal

Training uses token cross-entropy. Validation categorization F1 selects checkpoints. Downstream refinement uses FormalRx or LeanScorer feedback, with DeepSeek-verified success accumulated across rounds (Appendix H, Table 16).

## 18. Baselines

Qwen3 1.7B/4B/8B instruct, DeepSeek-v3.2, GPT-4.1, GPT-5-mini/5.2/5.3-Codex, Claude Sonnet 4/4.6, LeanScorer, and BLEU for the main tasks (Table 3). Additional ablations compare base models, joint/single/sequential/progressive training, and FormalAlign-style rule perturbations (Tables 7-9).

## 19. Metrics

Verdict and 28-way categorization use accuracy/precision/recall/macro-F1. Localization/correction combine exact-match counts with LLM-judged semantic equivalence into accuracy. OOD datasets only support verdict F1. Self-refinement reports local and accumulated Pass@8.

## 20. Main quantitative results

Table 3: FormalRx-8B verdict F1 `0.881`, categorization F1 `0.709`, localization accuracy `0.750`, correction accuracy `0.729`. Strongest frontier baseline Claude Sonnet 4.6 is `0.880/0.475/0.739/0.714`; the largest gap is categorization. OOD improvement is modest/noisy: on ConsistencyCheck FormalRx-8B F1 `0.596` versus Qwen3-8B `0.565`, while GPT-5-mini reaches `0.740` (Section 6.2, Table 4).

## 21. Ablations

Table 8: progressive training improves joint training from `0.881/0.709/0.750/0.729` to `0.899/0.761/0.778/0.792`; single-task models reach higher localization/correction but lose a unified output. Table 9: FormalAlign-style six-rule synthesis gives precision `0.968`, recall `0.053`, F1 `0.100`, versus SCI data F1 `0.881`. Table 5's non-monotonic 4B categorization shows scale alone is not explanatory.

## 22. Cost and compute

Appendix B.1: 16 NVIDIA GH200 nodes, BF16, ZeRO-2, effective batch 1,024, max sequence 3,072, 10 epochs, approximately two hours for 8B. No total GPU-hours/energy/price or synthesis/API cost is reported. Temperature, top-p, beam, seed, and repeated-run variance are missing.

## 23. Failure taxonomy

SCI has 28 categories: logical structure; object/function/operator/exponent/constant/index/order; infinity/extremum/cardinality/integration/geometry; positivity/bounds/domain/variable constraints; range shifts/errors; missing/redundant/incorrect premises; conclusion/auxiliary errors; Nat/integer truncation and operator precedence (Figure 2, Appendix F.1). Catch-alls make it operationally exhaustive but partly define errors by location rather than causal mechanism.

## 24. Semantic-faithfulness evaluation

The benchmark is mostly synthetic. Expert validation reports 86.2% re-tag accuracy, 94.7% agreement, and a 200-sample spot check with 98% correct labels (Section 3.2, Appendix C). Localization/correction evaluation relies partly on DeepSeek-v3.2 judgment, not formal equivalence. OOD binary results are much weaker than in-domain results and sensitive to class priors.

## 25. Code/data availability

FormalRx-Test exists on Hugging Face at revision `4b7c6b...`, public/ungated, Apache-2.0, with a 7,030-row JSONL. The project page says challenge inputs were released while diagnoses were withheld until the June 15 close; label completeness at the audited revision was not confirmed. HF exposes 1.7B/4B/8B model repositories. No source-code/synthesis repository or pinned training configuration is linked; the “Github Page” label points only to the project website.

## 26. Reproduction difficulty

High. Public inputs/models help, but training/synthesis code, group-aware manifests, exact Mathlib revision, prompts/decoding/seeds, API costs, and complete gold labels are not confirmed.

## 27. Strongest contribution

It turns semantic evaluation into an actionable, compositional interface and supplies a much richer failure taxonomy than binary alignment scores.

## 28. Strongest limitation

Random item-level splitting of synthetically modified examples can leak the same source statement/template across train and test, potentially inflating all in-domain metrics; the paper does not report a source-group split audit.

## 29. Claims not supported by experiments

- Pairwise-disjoint/collectively-exhaustive taxonomy is asserted by design, not established over all mathematical errors.
- “Systematic improvement” is shown only on a 100-problem, unmatched-budget refinement pilot.
- Correction accuracy is not a proof of NL/Lean semantic equivalence.
- In-domain F1 does not establish natural-error generalization.

## 30. Direct implication for my project

P03 is definitively no-go: FormalRx covers verdict, category, location, correction, dataset, model, and downstream feedback. P04 must use an independent faithfulness gate and ask whether faith-preserving alternatives change proofability. P07 must include SCI/benchmark-fault labels but avoid synthetic-family leakage. LeanSpec can at most be a cheap prefilter/router or representation diagnostic, not the main critic novelty.

## 31. Possible reusable implementation

Reuse the SCI schema as a failure-label vocabulary, the structured JSON diagnosis contract, and accumulated-best refinement metric. Build source-group splits and expert natural-error labels; compare FormalRx-8B, static checks, BPF, and LeanSpec similarity at matched cost.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | high | Outputs localized correction, directly adjacent to semantic patching. |
| P02 Sketch2Lean-IR | medium | Structured category/location can supervise IR repair. |
| P03 LeanSpec-Critic | fatal | Directly supersedes a binary/embedding critic. |
| P04 ProvableForm | high | Correction and refinement already connect diagnosis to candidate selection. |
| P05 AdaRetrieve | low | No retrieval. |
| P06 PatchMem | medium | Corrections are reusable patches, but no persistent memory. |
| P07 DynAlignBench | fatal in broad form | Releases a fine-grained semantic benchmark/taxonomy. |
| P08 LemmaMiner | low | No lemma mining. |
| P09 RepoCoherence | low | Statement-level only. |
| P10 AgentEvalLean | high | Structured feedback becomes a required agent ablation. |

## 33. One experiment this paper makes necessary

Rebuild FormalRx-Test with grouping by original seed and a natural multi-generator held-out split. Under one base formalizer and equal eight-sample/three-round/token/compiler budgets, compare binary LeanScorer, SCI category only, category+location, full correction, BPF, and human feedback; report paired success, semantic regressions, false-positive repair damage, and cost.

## 34. Questions or contradictions requiring cross-paper checking

1. How much Table 3 performance remains under seed-group and source-held-out splits?
2. Does FormalRx beat BPF on natural errors when both use the same calibration/test set and budget?
3. Are public FormalRx-Test diagnoses now fully released after the challenge, and at what revision?
4. Can corrected statements be certified by bidirectional proofs or expert adjudication rather than an LLM judge?
5. Does structured feedback help beyond simply giving the ground-truth correction template more tokens?

