# P0036 - The Signal-Coverage Matrix

> Evidence boundary: findings below come from arXiv:2606.28013v1, 13 pages, SHA-256 `7e95fbfd143e4fa40f9b8c92d61e63cd787e573f24ccd2dfefd00584c63042a8`, downloaded, text-extracted, and visually audited on 2026-07-16. The arXiv source tarball was also inspected; it contains TeX/figures but no analysis script or data release.

## 1. Citation and version

Chengxiao Dai, Zhaokun Yan, and Zhanhui Lin. *The Signal-Coverage Matrix: Stratifying Type and Semantic Errors in Statement Autoformalization*. arXiv:2606.28013v1 [cs.CL], 26 June 2026; 3rd AI for Math Workshop at ICML 2026.

## 2. Publication status

Workshop paper at the 3rd AI for Math Workshop at ICML 2026; no separate archival venue is claimed.

## 3. Problem definition

Statement autoformalization maps natural language $S$ to a Lean 4 signature $\sigma$ with a `sorry` body. A candidate can fail the type/elaboration stratum, the semantic stratum, both, or neither. The paper crosses elaborator pass/fail with an equivalence judge to label every output as true success (TS), type-only (TO), semantic-only (SO), or both-fail (BF) (Section 2, Figure 1).

## 4. Why the problem matters

Headline type-correctness (TC%) conflates recovering Lean surface/API form with preserving meaning. Elaboration feedback may increase TC while merely moving failures from TO to TS/SO or creating new semantic drift. The matrix makes those transitions and judge disagreement visible.

## 5. Inputs and outputs

- **Input:** NL theorem statement, candidate Lean signature, gold Lean signature for semantic comparison.
- **Outputs:** elaborator label, semantic-equivalence label, TS/SO/TO/BF cell; aggregate TC% = `(TS+SO)/n` and SF% = `TS/n`.
- **SAF output:** typed JSON IR (`imports`, `opens`, `objects`, `hypotheses`, `conclusion`) translated deterministically to Lean.

## 6. Formalization granularity

Statement-only autoformalization. Proof bodies remain `by sorry`; implementation/proof-stratum failures are explicitly out of scope.

## 7. Lean/Mathlib version

Infrastructure uses Lean 4.19.0 via LeanInteract, a pre-built Mathlib, and a 60-second elaboration timeout. The exact Mathlib commit/image is not reported.

## 8. Dataset construction

ProofNet# contributes 186 type-complex undergraduate textbook problems (Rudin, Munkres, Dummit-Foote, Artin, Axler, Herstein, Pugh, Putnam, Ireland-Rosen, Shakarchi). miniF2F-test contributes 244 type-simple olympiad problems. The two datasets bracket type-system complexity; no new natural-language corpus is constructed (Section 4).

![Signal-coverage matrix](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0036-signal-coverage/figures/figure-2-p004.png)

## 9. Train/dev/test split

No train/dev split is reported. Vanilla and method outputs are evaluation cells; the Opus/GTED calibration and bootstrap analyses use the same benchmark families. The paper does not publish an item-level held-out calibration manifest.

## 10. Contamination controls

DeepSeek V4-Pro is the primary subject; Qwen3.5-Plus and MiMo-v2.5-Pro are cross-family checks. Claude Opus 4.7 is described as disjoint from subject families. Open-weight models may overlap ProofNet training data. No source-level deduplication or pretraining cutoff audit is provided.

## 11. Method

Four approximately four-call methods are compared: Vanilla one-shot; Lean-Retry with three elaborator-feedback retries; Sample-Filter sampling four candidates and retaining the first elaborating one; and SAF, which refines a typed JSON IR for three iterations and uses a fixed approximately 30-line IR-to-Lean translator. Determinism of the translator is used as a causal-attribution probe for surface rewriting (Sections 2-3).

## 12. Agent state, actions, observations and tools

- **State:** NL statement, current signature/IR, error message, and retry count.
- **Actions:** generate or refine a signature/IR; translate; call elaborator; select a sample.
- **Observations:** Lean errors or pass; later semantic judge result.
- **Tools:** LeanInteract, pre-built Mathlib, Claude Opus 4.7 judge, GTED LSP backend, JSONL resume.

## 13. Retrieval component

No retrieval method is evaluated. SAF's `imports`/`opens` fields encode environment names but do not retrieve premises. Unknown Mathlib identifiers are a major durable TO failure.

## 14. Verifier/compiler feedback

The Lean elaborator is complete for type failures but silent on semantically wrong yet well-typed statements. Lean-Retry and SAF feed compiler errors back for $K=3$; Sample-Filter uses elaboration as a filter. A 60-second timeout can create operational failures.

## 15. Memory

Only within-candidate IR/signature and retry history. No cross-problem memory or persistent API-name cache is measured.

## 16. Search/planning

No tree search. Vanilla is one-shot; Lean-Retry is sequential refinement; Sample-Filter is parallel sampling; SAF plans through typed fields but not a learned search policy.

## 17. Reward or selection signal

Elaborator pass/fail selects retries/candidates. Semantic labels are post-hoc evaluation only. SAF's deterministic IR translator isolates LLM sampling from surface-form changes; no learned reward or RL is used.

## 18. Baselines

Vanilla, Lean-Retry, Sample-Filter, SAF; subject models DeepSeek V4-Pro (49B active/1.6T total MoE), Qwen3.5-Plus (480B-class), and MiMo-v2.5-Pro. Judges: Claude Opus 4.7 cross-judge and GTED at threshold $\tau=0.5$.

## 19. Metrics

TC%, Opus SF%, GTED SF%, TS/SO/TO/BF counts, 4x4 per-problem transition matrices, per-stratum recovery rates, Wilson 95% intervals, bootstrap 95% intervals (10,000 resamples, seed 20260512), Fisher exact tests, linear-fit $R^2$, and judge precision/recall.

## 20. Main quantitative results

On DeepSeek V4-Pro x ProofNet# (n=186), Table 1 gives Vanilla `(TS,SO,TO,BF)=(95,16,61,14)`, Lean-Retry `(131,10,41,4)`, Sample-Filter `(131,11,37,7)`, SAF `(129,11,39,7)`. TC% is 59.7, 75.8, 76.3, 75.3; Opus SF% is 51.1, 70.4, 70.4, 69.4. Every method recovers 23/61 Vanilla TO cases (37.7%, Wilson 95% CI [26.6, 50.3]).

GTED at $\tau=0.5$ gives SF% 44.1, 44.1, 43.5, and 32.3 for Vanilla, Lean-Retry, Sample-Filter, and SAF, versus Opus's 51.1, 70.4, 70.4, and 69.4. The cross-cell fit predicts $\Delta TC$ with $R^2=0.957$ across six model/dataset cells.

![K saturation and cross-model TC](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0036-signal-coverage/figures/figure-6-p008.png)

## 21. Ablations

K-saturation for SAF rises from TC 50.5% at K=0 to 72.0, 74.7, and 75.3% at K=1,2,3; the first retry supplies +21.5 points and later retries only +3.3. All three feedback methods converge within one point. Per-problem transitions show 14/16 Vanilla SO rescued but eight new SO cases created by Lean-Retry, leaving semantic turnover nearly net-flat. Judge taxonomy attributes 30-56% of GTED false negatives to elaborator-forced surface rewrites.

## 22. Cost and compute

The paper reports approximately four LLM calls per method, K=3, N=4, 60-second elaboration timeout, and 10,000 bootstrap resamples. It does not report GPU/CPU hardware, token counts, monetary cost, concurrency, model API snapshots, or total wall time. Equal call counts are not equal token or verifier cost.

## 23. Failure taxonomy

TO: unknown identifier, failed instance/type elaboration, malformed API name; SO: typechecks but denotes wrong proposition; BF: both; TS: pass and equivalent. Opus-vs-GTED disagreements are classified as Notational, Idiomatic, Structural, and Residual. Two gold formalization bugs (Ireland-Rosen exercise 1.30 and Dummit-Foote exercise 7.2.2) create a durable SO floor; one durable TO uses `Solvable` instead of Mathlib's `IsSolvable`.

## 24. Semantic-faithfulness evaluation

Semantic labels rely primarily on Claude Opus 4.7, with GTED calibrated to 94.4-95.0% precision at $\tau=0.5$. Opus and GTED disagree by 26-37 points on elaborator-feedback outputs (only 7 points on Vanilla). Neither judge is an expert gold audit for every item; GTED is incomplete and penalizes equivalent surface rewrites. The paper explicitly says SF% is not a certificate.

## 25. Code/data availability

The PDF links no public repository or dataset. Its arXiv source tarball (downloaded 2026-07-16) contains `main.tex`, figures, and bibliography but no scripts/data; the text's “supplementary script” locator is absent. Thus the reported 186/244 item-level outputs, prompts, and case audit cannot currently be independently replayed.

## 26. Reproduction difficulty

**Very high.** Missing item manifests, generated outputs, exact Mathlib image, prompts, model/API revisions, data/code, and judge traces block direct replay. Reimplementation also needs BEq+/GTED and a deterministic Lean 4.19 environment.

## 27. Strongest contribution

The TS/SO/TO/BF decomposition turns a scalar TC gain into a mechanistic transition analysis and exposes semantic turnover and judge-dependent SF inflation. The observed 23/61 TO recovery regularity is a useful benchmark design prior.

## 28. Strongest limitation

The matrix labels depend on two imperfect semantic judges and a benchmark with two discovered gold-specification bugs; without released item-level artifacts, the central regularity is difficult to audit.

## 29. Claims not supported by experiments

- The 23/61 recovery rate is not shown to generalize beyond the six tested model/dataset cells or K<=3.
- SAF is a diagnostic probe, not evidence that typed IR improves state of the art; its aggregate performance is tied to other feedback methods.
- GTED's 95% precision calibration does not establish high recall or semantic completeness.
- “No published account” and historical priority claims are broad literature statements, not experimentally proven.

## 30. Direct implication for my project

P07 should require every autoformalization benchmark to report TS/SO/TO/BF, per-item transitions, compiler errors, semantic judge provenance, and gold-audit status. P01/P02 can use TO vs SO to distinguish representation/API failures from semantic drift. P10 should report whether agent feedback rescues type errors while creating semantic turnover.

## 31. Possible reusable implementation

Reuse the 2x2 matrix, 4x4 transition table, per-stratum recovery rates, Wilson/bootstrap routines, and explicit `unknown`/judge-disagreement fields. Add expert labels, source hashes, calibration/test split, and a canonicalized AST judge alongside GTED.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | medium | Compiler feedback is decomposed, but no local proof patch study. |
| P02 Sketch2Lean-IR | high | SAF is a typed JSON IR with deterministic translation. |
| P03 LeanSpec-Critic | critical adjacency | Direct semantic-vs-type evaluation and dual judges. |
| P04 ProvableForm | high | Gold bugs and semantic-only cells motivate proof-aware selection. |
| P05 AdaRetrieve | low | No retrieval component. |
| P06 PatchMem | low | No persistent memory. |
| P07 DynAlignBench | critical | Evaluation-science framing and cell labels overlap directly. |
| P08 LemmaMiner | low | No lemma mining. |
| P09 RepoCoherence | low-medium | Statement-level only, no repository coherence. |
| P10 AgentEvalLean | high | Required semantic/type trajectory fields, but no general agent architecture. |

## 33. One experiment this paper makes necessary

Build a released natural-error benchmark with expert source labels and fixed Lean/Mathlib pins. For each candidate, log elaborator pass, semantic judge, proofability, and gold-audit status; compare vanilla, retry, sample-filter, typed IR, retrieval, and agent methods at equal token/compiler budgets. Report TS/SO/TO/BF transitions and judge disagreement, not just TC/SF.

## 34. Questions or contradictions requiring cross-paper checking

1. Does P0011's controlled paraphrase suite explain the same TO/SO split without relying on generated gold bugs?
2. Can P0035's probe-based BPF resolve cases where Opus and GTED disagree, especially convention/idiomatic drift?
3. Does P0028's human review reduce the durable SO floor seen here?
4. Are all 186 ProofNet# gold statements valid, given the two identified errors?
5. How much of SAF's deterministic translator effect is caused by fixed prompts rather than IR structure?
6. Can the 23/61 rate survive an independent model family and a withheld dataset?
