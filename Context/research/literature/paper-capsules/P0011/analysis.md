# P0011 - Characterizing Paraphrase-Induced Failures in Lean 4 Autoformalization

> The queue calls this work “Surface Sensitivity in Lean 4 Autoformalization”; the inspected PDF title is *Characterizing Paraphrase-Induced Failures in Lean 4 Autoformalization*. Evidence below is from arXiv:2604.23135v2, 8 pages, SHA-256 `65521b7511d8c9daff6500ccf28ae4c62a81c99b7f510a98d0dfdd4a6eef6a44`, downloaded and visually audited on 2026-07-16.

## 1. Citation and version

William Feng, Ethan Lou, and Aryan Sharma. *Characterizing Paraphrase-Induced Failures in Lean 4 Autoformalization*. arXiv:2604.23135v2 [cs.LG], 17 May 2026; first version 25 April 2026.

## 2. Publication status

Preprint. No accepted venue is claimed in the inspected PDF.

## 3. Problem definition

Given a theorem's canonical natural-language statement and a meaning-preserving paraphrase, generate Lean 4 statements for both and measure whether the pair remains equivalent. The paper asks whether apparent paraphrase sensitivity reflects semantic disagreement or failures to produce compilable Lean code.

## 4. Why the problem matters

Most autoformalization benchmarks use one canonical wording, so they cannot reveal instability to ordinary linguistic variation. A model that understands the mathematics but hallucinates an API identifier after a paraphrase is a different engineering problem from a model that changes the proposition.

## 5. Inputs and outputs

- **Input:** ProofNet#/miniF2F natural-language theorem, plus one deterministic regex/context-guarded paraphrase rule.
- **Output:** baseline and perturbed Lean signatures, compile labels, BEq+ equivalence, and GTED structural score.
- **Pair label:** surface-consistent iff both outputs compile and BEq+ proves equivalence; non-compiling outputs count as non-equivalent.

## 6. Formalization granularity

Paired statement-level autoformalization. Proof bodies are stripped/represented by a `sorry` block; no proof synthesis or repository-level repair is evaluated.

## 7. Lean/Mathlib version

The paper does not state an exact Lean release or Mathlib commit. It refers to a pinned version for API-identifier failures and uses BEq+/GTED tooling. Exact environment is therefore unknown.

## 8. Dataset construction

The authors define 60 named paraphrase rules across 11 categories (concept rename, conditional, discourse, quantifier, verbosity, type/notation, and others). Math spans `$...$` are masked, guards prevent unsafe matches, and each rule cites a textbook justification for meaning preservation. Of the suite, 14 rules trigger on ProofNet# (185 theorems) and 37 on miniF2F (244 problems); these are coverage counts, not disjoint partitions.

![Surface consistency and category results](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0011-surface-sensitivity/figures/figure-1-p003.png)

## 9. Train/dev/test split

No train/dev split or held-out theorem split is reported. The same benchmark families supply all rule/model comparisons and bootstrap intervals. Rule construction is deterministic but not separated from evaluation by source chapter or theorem hash.

## 10. Contamination controls

GPT API repeatability is checked with 50 identical paired requests per model (byte-identical outputs); open-weight models run at temperature 0. The paper acknowledges ProofNet overlap in Kimina and DeepSeek training data. No source deduplication or pretraining cutoff audit is supplied.

## 11. Method

Apply one rule to the NL statement, call each model on baseline and perturbed inputs, compile both outputs, then run BEq+ bidirectional proof search and GTED AST similarity. BEq+ is primary and GTED is an independent structural cross-check; a wrapper patch strips duplicate `import Mathlib` preambles for Herald outputs.

## 12. Agent state, actions, observations and tools

This is a batch evaluator, not an autonomous agent. State is one NL pair and model output pair; actions are deterministic rewrite, generation, compile, BEq+ check, and GTED extraction. Observations are compiler errors, equivalence success/failure, and AST score. No persistent memory or interactive repair loop is used.

## 13. Retrieval component

No retrieval method is evaluated. ProofNet# failures expose missing Mathlib API names, while miniF2F failures expose syntax/elaboration instability; retrieval-augmented identifier resolution is proposed only as future work.

## 14. Verifier/compiler feedback

Lean compilation is an evaluation signal, not feedback to the generator. Non-compiling outputs are classified as non-equivalent, so code-generation failures dominate the measured inconsistency. BEq+ calls bounded bidirectional proof search; GTED parses typed operator trees.

## 15. Memory

None beyond the current independent request/pair. Repeated requests are used only to establish API determinism.

## 16. Search/planning

No planning or iterative search. Rule application and model prompting are one-shot; BEq+ proof search occurs after generation.

## 17. Reward or selection signal

No training reward. The selection/evaluation signal is BEq+ pair equivalence, with compile rate and GTED used for decomposition and cross-checking.

## 18. Baselines

Frontier models: GPT-5.4, o3, o1, o4-mini. Open-weight 7B autoformalizers: Kimina, Herald, DeepSeek-Prover-V2. Baseline input is the canonical wording; perturbed input is each rule rewrite. There is no compiler-feedback baseline.

## 19. Metrics

Surface consistency (BEq+-equivalent baseline/perturbed pair fraction), compile rate per direction, compile-both count, per-category/per-rule BEq+ rates, compile-error taxonomy, GTED median/mean/quantiles, and 95% bootstrap confidence intervals (5,000 iterations for Figure 2; 95% intervals throughout).

## 20. Main quantitative results

Across frontier models, surface consistency ranges 19.1-49.5% on ProofNet# and 44.5-55.5% on miniF2F (Figure 1). Directional compile rates are only 11-24%, so most inconsistency has at least one non-compiling output. On compile-both pairs, BEq+ equivalence is high and pooled GTED median is 1.000 (mean 0.934 over 401 pairs; Table 6).

ProofNet# compile failures are 34.4-50.3% unknown identifiers, 10.1-19.2% syntax, and 10.1-23.2% elaboration (Table 2). miniF2F failures are 18.5-21.1% unknown identifiers, 21.9-48.4% syntax, and 24.7-39.2% elaboration. Pooled category consistency is lowest for miniF2F concept rename (5.0%) and highest for quantifier (58.6%); ProofNet# conditional restructuring is only 25.1% (Figure 1/Table 3).

![Per-rule heatmap](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0011-surface-sensitivity/figures/figure-3-p007.png)

## 21. Ablations

There is no model architecture ablation. Comparisons across seven models, rule categories, datasets, frontier/open-weight panels, and BEq+/GTED provide stress tests. On the ten ProofNet# rules shared by GPT and open-weight models, surface consistency ranges 19.8-55.6%; Kimina reaches 0% on some rules (Table 5). Repeated identical requests establish generation determinism, not robustness.

## 22. Cost and compute

The paper reports temperature 0 for open-weight models and deterministic GPT API outputs, but no GPU type/count, inference time, token budget, API price, concurrency, or model snapshot. Open-weight max output tokens are 2,048 and prompts use each model's recommended template (Appendix B.2). Exact cost comparison is therefore unavailable.

## 23. Failure taxonomy

The controlled taxonomy is unknown identifier, syntax, elaboration, and other (type/import/miscellaneous). Dataset-specific patterns are central: ProofNet# needs Mathlib API/typeclass navigation, while miniF2F maps vocabulary directly to formal identifiers. Table 4 illustrates semantic weakening and API hallucination after harmless wording edits.

## 24. Semantic-faithfulness evaluation

BEq+ is sound but incomplete: bidirectional proof search can fail on mathematically equivalent formulations. The paper gives an “infinite number” example where two valid Lean formulations are judged non-equivalent. GTED is a structural cross-check and likewise penalizes surface notation. Thus low surface consistency is a conservative robustness floor, not proof of semantic disagreement.

## 25. Code/data availability

The PDF points to `https://anonymous.4open.science/r/F232/`. An HTTP audit on 2026-07-16 returned 401 for the repository page and 404 for guessed API/README paths; no public code revision, license, data manifest, or checkpoint could be verified. The arXiv PDF/appendices remain the only accessible artifact.

## 26. Reproduction difficulty

**High.** The rule specification, exact theorem-item mapping, pinned Lean/Mathlib environment, prompts, model snapshots, BEq+ patch, and code are not publicly recoverable from the audited link. Reimplementation is possible conceptually but cannot reproduce exact tables without author artifacts.

## 27. Strongest contribution

A clean decomposition showing that paraphrase instability mostly comes from code-generation/compilation failures, with distinct error families for library-heavy ProofNet# and vocabulary-heavy miniF2F. Deterministic rules make the perturbations interpretable.

## 28. Strongest limitation

The primary equivalence metric is incomplete and the release is inaccessible, so the paper cannot establish whether the reported non-equivalence rates reflect semantic drift, checker weakness, or both.

## 29. Claims not supported by experiments

- “Meaning-preserving” rules are justified by references and guards but not independently expert-labeled at scale.
- The observed patterns do not establish robustness on multilingual, notational, adversarial, or multi-axis paraphrases, which the authors acknowledge.
- Open-weight overlap means their rates are not clean generalization evidence.
- Targeted training interventions are proposed, not evaluated.

## 30. Direct implication for my project

P07 should include deterministic paraphrase pairs and report compile/type/semantic cells separately. P01 can use its error taxonomy to stratify repair edits; P02 can test whether a typed IR reduces surface/API sensitivity. P10 must log whether compiler feedback fixes paraphrase failures without changing the intended statement.

## 31. Possible reusable implementation

Reuse the 60-rule schema (pattern, guard, transformation, reference), masked math spans, paired-output manifest, compile-error taxonomy, and BEq+/GTED dual report. Add source hashes, expert semantic labels, a held-out calibration/test split, and a stronger canonicalized equivalence oracle.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | high | Provides a concrete compiler-failure taxonomy and repair-target distribution. |
| P02 Sketch2Lean-IR | medium-high | Typed/structured representations are a natural response to surface sensitivity. |
| P03 LeanSpec-Critic | high | BEq+/GTED already evaluate semantic/structural agreement. |
| P04 ProvableForm | medium | Compile failures and equivalence are separated, but no proof-aware selector. |
| P05 AdaRetrieve | medium | Unknown identifiers motivate retrieval, but no retriever is evaluated. |
| P06 PatchMem | low | No persistent memory. |
| P07 DynAlignBench | critical adjacency | Direct paraphrase-robustness benchmark contribution. |
| P08 LemmaMiner | low | No lemma mining. |
| P09 RepoCoherence | low | Isolated theorem pairs only. |
| P10 AgentEvalLean | medium-high | Supplies a required surface-sensitivity stress slice, not an agent protocol. |

## 33. One experiment this paper makes necessary

Release a source-hashed paraphrase benchmark with expert semantic labels and exact Lean/Mathlib pins. Compare one-shot, compiler-retry, identifier retrieval, typed-IR, and full agent methods at matched tokens/calls; report TS/SO/TO/BF, BEq+/GTED disagreement, compile-error categories, and paired confidence intervals.

## 34. Questions or contradictions requiring cross-paper checking

1. Does P0036's TS/SO/TO/BF matrix reproduce P0011's finding that compile-both pairs are mostly equivalent?
2. Can P0035 BPF detect the semantic weakening in Table 4 when BEq+ is incomplete?
3. Does P0010 FormalAlign score paraphrase pairs better than compiler/API diagnostics on an independent rule set?
4. How much of Kimina/DeepSeek sensitivity is training overlap versus code-generation instability?
5. Which API-retrieval strategy fixes ProofNet# unknown identifiers without increasing semantic drift?
6. Are 11-24% compile rates a property of the benchmark prompts or the hidden model/environment versions?
