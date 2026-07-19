# P0010 - FormalAlign

> Evidence boundary: paper claims below come from arXiv:2410.10135v1. Repository observations are a separate audit at commit `8de2b4385cc46480d26e7af66e00cafa2d406746` on 2026-07-16.

## 1. Citation and version

Jianqiao Lu, Yingjia Wan, Yinya Huang, Jing Xiong, Zhengying Liu, and Zhijiang Guo. *FormalAlign: Automated Alignment Evaluation for Autoformalization*. arXiv:2410.10135v1 [cs.CL], 14 October 2024.

## 2. Publication status

The PDF labels itself "Work in progress" on every main-text page. No peer-reviewed venue is claimed in the inspected version.

## 3. Problem definition

Given an informal mathematical input and a generated Lean 4 statement, estimate whether the two are semantically aligned. The task is explicitly different from checking whether Lean accepts the statement: Figure 1 gives a type-correct but semantically wrong target. FormalAlign casts evaluation as binary selection under a scalar alignment score (Sections 1 and 3.2).

## 4. Why the problem matters

Typechecking establishes formal well-formedness, not correspondence to the source. BLEU rewards surface overlap and can miss a changed theorem. A scalable autoformalizer therefore needs a semantic gate before proof generation or human review (Introduction, Figure 1).

## 5. Inputs and outputs

- Input: natural-language theorem/problem `NL_i` and candidate Lean statement `FL_i`.
- Output: certainty score `V_cer`, representation-similarity score `V_sim`, averaged score `V_align`, and an aligned/misaligned decision using threshold 0.7 (Sections 3.1-3.2; Equation (5); Section 4.1).

## 6. Formalization granularity

Single theorem statements, not proof terms, files, projects, or evolving libraries. Evaluation examples are isolated FormL4 and miniF2F statements (Section 4.1).

## 7. Lean/Mathlib version

The paper says Lean 4 and uses a Lean 4 REPL (Introduction footnote; Appendix A), but reports neither a Lean release nor a Mathlib revision. The audited repository also contains no pinned toolchain or manifest. Exact replay is therefore not frozen.

## 8. Dataset construction

Training combines FormL4 and MMA positive NL/formal pairs. Positives are augmented with corrupted formal statements produced by six strategies: premise removal, variable removal, type conversion, operator replacement, number replacement, and permutation (Section 4.1, Table 2). The paper is internally inconsistent about whether each positive receives 20 or 21 negatives.

## 9. Train/dev/test split

Evaluation is on FormL4-Basic, FormL4-Random, miniF2F-valid, and miniF2F-test after synthetic augmentation (Section 4.1, Appendix C.2). There is no clearly identified development set for threshold or hyperparameter selection. The human sample of 80 items is later used to search for the best threshold (Appendix C.2), so it is not a clean held-out test.

## 10. Contamination controls

The appendix describes filtering generated negatives by model loss, but does not report source-level deduplication between FormL4/MMA training data and the four evaluation sets, theorem-name normalization, or MinHash/semantic duplicate checks. miniF2F is public and widely represented in model training corpora. Contamination risk is therefore unresolved, not demonstrated absent.

## 11. Method

FormalAlign full-parameter fine-tunes Mistral-7B with two objectives. The sequence loss teaches NL-to-formal generation; a contrastive loss aligns the last hidden states of paired NL/formal sequences and separates in-batch mismatches (Section 3.1, Equations (1)-(2)). At inference, it averages token-generation certainty and cosine representation similarity (Section 3.2, Equations (3)-(5)).

## 12. Agent state, actions, observations and tools

Not an agent. There is no persistent state, action policy, compiler-in-the-loop trajectory, or tool-use loop. The Lean REPL is used to construct/check data, while evaluation itself is a single model forward/generation computation.

## 13. Retrieval component

None reported. No theorem/library retrieval, RAG, or premise selection is part of the method.

## 14. Verifier/compiler feedback

Lean is used as a validity filter during data preparation and as a comparator signal, but compiler diagnostics do not feed an iterative repair policy (Figure 1; Appendix A).

## 15. Memory

None beyond model parameters and the current input pair.

## 16. Search/planning

None. Thresholding a one-shot score replaces search.

## 17. Reward or selection signal

Training minimizes `L_AF + L_align` (Equation (2)). Inference ranks/selects by `V_align = (V_cer + V_sim)/2` (Equation (5)); binary detection uses threshold 0.7 in the main experiments (Section 4.1).

## 18. Baselines

GPT-4, GPT-3.5, LLaMA-7B, DeepSeekMath-Base-7B, and Mistral-7B; the latter three are evaluated as alternative base models. Loss and score-component ablations are also reported (Section 4.2, Tables 3-6).

## 19. Metrics

Alignment-Selection (AS), precision, and recall. AS measures whether the positive is selected over its generated corruptions; it is not a calibrated real-world drift prevalence metric (Section 4.1).

## 20. Main quantitative results

Table 3 reports FormalAlign AS/precision/recall of `99.21/93.65/86.43` on FormL4-Basic, `85.85/86.90/89.20` on FormL4-Random, `66.39/68.58/60.66` on miniF2F-valid, and `64.61/66.70/63.37` on miniF2F-test. GPT-4 scores `88.91/26.33/88.69`, `90.52/28.56/90.02`, `64.34/44.58/90.98`, and `68.31/51.11/94.65`, respectively. FormalAlign therefore does not dominate GPT-4 in AS on FormL4-Random or miniF2F-test, despite much higher precision.

## 21. Ablations

Table 5: CE-only AS is `98.64/82.81/52.45/54.32`; contrastive-only is `59.05/57.55/36.07/30.86`; the combined loss is `99.21/85.85/66.39/66.70` across the four datasets. Table 6 separates certainty and similarity scores; certainty carries most performance. These are useful component ablations, but there is no equal-compute external semantic evaluator or real-error ablation.

## 22. Cost and compute

Appendix C.1 reports 8 NVIDIA A100 40GB GPUs, full-parameter fine-tuning for one epoch, AdamW, and maximum length 2048. The prose says batch size 512 and learning rate `2e-6`; Table 7 says global batch size 128 and `5e-6`. No wall time, token count, energy, or inference cost is reported. GPT-4/GPT-3.5 use temperature 0, but complete prompt/retry accounting is absent.

## 23. Failure taxonomy

The controlled taxonomy is exactly the six Table 2 perturbations. It omits many realistic failures: wrong implicit convention, quantifier-scope changes, over-generalization, under-specification, vacuous hypotheses, equivalent but structurally different formalizations, library coercion drift, and errors introduced jointly across multiple clauses.

## 24. Semantic-faithfulness evaluation

The 80-example human study in Appendix C.2 reports human average correctness `79.58%`, Fleiss' kappa `0.49`, FormalAlign `65%`, and GPT-4o `47.5%`. The threshold was optimized on the same sample. Synthetic corruptions dominate the main evaluation and inter-annotator agreement is only moderate, so this is suggestive rather than a certification result. The text and Table 11 also disagree on the annotator count.

## 25. Code/data availability

The paper claims both dataset and code at `rookie-joe/FormalAlign`. At audited commit `8de2b438...`, the repository contains datasets, misalignment-generation utilities, and annotations, but no training/evaluation implementation, released checkpoint, environment lock, or license. Thus data are partially available; the core model code and weights needed to reproduce Tables 3-6 are not.

## 26. Reproduction difficulty

High. The central training code/checkpoint is absent, the environment is unpinned, hyperparameters conflict, split provenance is incomplete, and the threshold protocol leaks its human sample into selection.

## 27. Strongest contribution

It makes semantic alignment a first-class evaluation problem and supplies a learned, inexpensive scoring baseline with explicit synthetic perturbations, instead of equating Lean acceptance with correctness.

## 28. Strongest limitation

The claimed semantic evaluator is validated primarily on generator-defined token-level corruptions, not natural failures from independent autoformalizers under a frozen, human-audited contract.

## 29. Claims not supported by experiments

- "Significantly reduces the need for manual verification" is not tested in a human-time or downstream-quality study.
- "First automated framework" is a broad priority claim not established experimentally.
- General semantic alignment is stronger than what six synthetic drift operators and 80 human examples establish.
- Public code availability is contradicted by the audited repository contents.

## 30. Direct implication for my project

P03 cannot be packaged as a new standalone alignment critic: FormalAlign already occupies learned NL/Lean scoring, and P0035 goes further with proof-based probes. LeanSpec's multi-view contrastive encoder is technically adjacent; any extension must show downstream value under independent drift and must clearly distinguish representation retrieval from semantic certification.

## 31. Possible reusable implementation

Reuse the public corruption generator and annotation format as one stress-test slice. Treat `V_cer` and a LeanSpec-style contrastive similarity as cheap triage baselines before expensive proof-based checks. Do not treat either as a certificate.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | low | No repair loop; useful only as an error selector baseline. |
| P02 Sketch2Lean-IR | medium | Learned representation alignment could score IR/statement candidates. |
| P03 LeanSpec-Critic | critical | Directly claims automated NL/Lean alignment scoring. |
| P04 ProvableForm | high | Alignment plus provability is the natural next combination. |
| P05 AdaRetrieve | low | No retrieval/router. |
| P06 PatchMem | low | No memory. |
| P07 DynAlignBench | high | Existing synthetic alignment benchmark and human sample define closest work. |
| P08 LemmaMiner | low | No lemma mining. |
| P09 RepoCoherence | low | Isolated statements only. |
| P10 AgentEvalLean | medium | Supplies a non-agent semantic metric/baseline but no agent protocol. |

## 33. One experiment this paper makes necessary

Freeze an independent set of naturally occurring outputs from at least two autoformalizers, have Lean experts label faithfulness before model scoring, and compare compiler-only, BLEU, certainty, LeanSpec embedding similarity, FormalAlign-style combined score, an LLM judge, and proof-based BPF under paired accuracy-cost curves. Thresholds must be selected on a disjoint calibration set.

## 34. Questions or contradictions requiring cross-paper checking

1. Does P0035's proof-based BPF retain its reported advantage on the same natural-error set and cost budget?
2. Does P0037's drift benchmark cover errors outside FormalAlign's six perturbations?
3. Why do Appendix C.1 prose and Table 7 disagree on batch size and learning rate?
4. Are there 20 or 21 negatives per positive, and how are duplicate corruptions handled?
5. Was the human study conducted with three or four experts, and was any untouched test set used after threshold search?
6. How much of the score gain remains after exact and semantic deduplication against FormL4/MMA training data?

