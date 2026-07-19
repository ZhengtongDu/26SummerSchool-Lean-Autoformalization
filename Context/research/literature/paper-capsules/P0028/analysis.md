# P0028 - Lean-GAP

> Evidence boundary: paper findings are from arXiv:2606.02588v1. Dataset and environment claims were separately checked against Kaggle metadata on 2026-07-16.

## 1. Citation and version

Seewoo Lee et al. (13 authors). *Lean-GAP: A Dataset of Formalized Graduate Algebra Problems*. arXiv:2606.02588v1 [cs.LO], 20 May 2026.

## 2. Publication status

The manuscript labels itself a preprint. No accepted venue is claimed in the inspected PDF.

## 3. Problem definition

Create a machine-readable, semantically reviewed Lean 4 statement corpus for graduate algebra exercises, and use the full Dummit-Foote exercise list to measure whether autoformalizers produce elaborating and faithful statements (Sections 2-4).

## 4. Why the problem matters

Existing theorem-proving benchmarks emphasize short competition problems. Graduate algebra has implicit hypotheses, notation inherited from surrounding text, and concepts that may be absent or renamed in Mathlib. Lean-GAP exposes these data and semantic bottlenecks rather than treating compilation as correctness.

## 5. Inputs and outputs

- Input: scanned Dummit-Foote exercise pages, OCR LaTeX, informal rewrite, and an LLM candidate.
- Output: a self-contained Lean theorem statement with `by sorry` proof placeholder, informal rewrite, review record, and CI elaboration result. For evaluation, each model emits a `.lean` file per source exercise.

## 6. Formalization granularity

Exercise/theorem-statement level. The released 430 items are not completed proofs; they are formal specifications. The source target is 1,966 exercises over the whole textbook, not a project dependency graph.

## 7. Lean/Mathlib version

Section 4.1 and Appendix A.5 pin elaboration to `leanprover/lean4:v4.29.1` and Mathlib revision `5e932f9`. The workflow says declarations are updated as toolchains evolve, so the benchmark needs an item-level revision for exact historical replay.

## 8. Dataset construction

Pages are rendered/cropped with `pdftoppm`, converted with Mathpix Convert API, rewritten into self-contained statements, then formalized by humans or an LLM with a constrained prompt (Sections 3.1-3.2). Each pull request has at most ten exercises. At least two people (contributor and maintainer) check informal-formal correspondence before merge; GitHub CI checks elaboration (Section 3.3, Figure 1).

## 9. Train/dev/test split

No train/dev/test split is defined. The 430 released reviewed statements form a dataset; the model comparison prompts all 1,966 exercises and reports per-exercise outcomes. This is a benchmark corpus, not a supervised learning split.

## 10. Contamination controls

Human semantic review is a strong release gate. There is no audit of textbook presence in model pretraining, no source-level contamination split, and no held-out chapter protocol. The textbook is a public standard source, so model comparison should be interpreted as capability measurement, not clean generalization.

## 11. Method

The pipeline is OCR -> self-contained informal rewrite -> Lean statement generation -> CI elaboration -> independent semantic review -> merge. Evaluation compares five single-shot models and a Codex compiler-feedback loop. Suspicious patterns C1-C11 detect `sorry` abuse or vacuous structures; an LLM judge scores semantic faithfulness (Sections 4.1-4.2, Appendix A.1-A.2).

## 12. Agent state, actions, observations and tools

The dataset workflow has human/CI state: exercise selection, rewrite, formalize, PR, elaboration result, semantic review, revision, merge. Codex maintains the failed code and Lean error message across retries. Single-shot baselines have no state. Tools include Mathpix, GitHub Actions, Lean elaborator, and the Codex loop.

## 13. Retrieval component

No retrieval system is evaluated. The prompt assumes `import Mathlib`; missing or renamed definitions are a principal failure mode. No RAG corpus, premise selection, or retrieval budget is reported.

## 14. Verifier/compiler feedback

CI elaboration is a hard gate for reviewed data. In evaluation, Codex receives compiler errors and retries, while single-shot models do not. The paper explicitly warns that elaboration is necessary but insufficient and uses C1-C11 plus semantic judgment.

## 15. Memory

Reviewed dataset history and PR discussion preserve human memory. The single-shot systems have none; Codex carries only the current failed file/error loop. No cross-exercise repair memory or retrieval cache is measured.

## 16. Search/planning

Single-shot generation is one API call. Codex performs compiler-grounded retries, but retry count, stopping rule, and token/call budget are not specified enough to make it a matched agent baseline.

## 17. Reward or selection signal

For Codex, compiler error reduction and successful elaboration guide retries. For dataset acceptance, CI pass plus maintainer semantic sign-off is the selection signal. The LLM judge score is descriptive, not a training reward.

## 18. Baselines

GPT-5, Gemma4-31B (think), Goedel-Formalizer-V2-32B, Qwen3.6-35B-A3B, DeepSeek-R1-Distill-Qwen-32B, and Codex agent loop. The Codex comparison is explicitly reference-only because it has compiler feedback.

## 19. Metrics

Table 1 reports per-exercise any-pass, all-pass, fail, and missing. Table 2 reports Lean error categories. Table 3 reports an Opus 4.7 five-axis semantic score and faithful/partial/unfaithful/vacuous labels. C1-C11 and issue-code counts appear in Tables 4-5. Compute uses wall-clock and prompt/output tokens in Table 6.

## 20. Main quantitative results

Across 1,966 exercises, Table 1 gives any-pass: GPT-5 867/44.1%, Gemma 233/11.9%, Goedel 711/36.2%, Qwen 422/21.5%, DeepSeek 106/5.4%, Codex 1,877/95.5%. All-pass counts are 577, 132, 658, 306, 80, and 1,857. Only 7 exercises are solved by every system; 654 by exactly one; 60 fail universally. Table 3's GPT-5 semantic mean is 3.45 with 45.1% faithful, 46.8% partial, 5.9% unfaithful, and 2.2% vacuous; Codex mean 3.56 with 51.2/38.4/5.8/4.6%.

## 21. Ablations

There is no architecture ablation. The meaningful comparisons are single-shot versus compiler-feedback Codex, C1-C11 detection, and issue-code distributions. The paper also provides qualitative corrected examples, including a reversed list fold and an omitted `n >= 2` condition (Section 5.2), which function as negative case studies.

## 22. Cost and compute

Open-weight single-shot runs total 165.2 hours and 32.19M output tokens (Table 6): Gemma 43.9h/7.56M, Goedel 10.3h/1.83M, Qwen 64.4h/17.54M, DeepSeek 46.6h/5.26M, on one H100/H200 NVL with Q4_K_M except Goedel Q8_0. Approximately 80 exploratory GPU-hours are additional. API model and Codex costs are excluded. Thus Codex's 95.5% is not a fixed-budget architecture comparison.

## 23. Failure taxonomy

Compiler failures: unknown identifier, synthInstance failure, invalid field, noncomputable dependency, and other (Table 2). Suspicious statement patterns C1-C11 cover `sorry` in definitions/statements, vacuous `True`, malformed typeclasses, and hidden placeholders (Appendix A.1). Semantic issue codes include wrong object, missing hypothesis, weak conclusion, wrong structure, and related categories (Appendix A.2/Table 5). Qualitative failures include Mathlib absence, source error, and natural-number subtraction semantics.

## 24. Semantic-faithfulness evaluation

The release benchmark uses two-person mathematician review, the strongest evidence in the paper. Model outputs use an uncalibrated Claude Opus 4.7 judge, and the authors explicitly say it is a relative signal, not item-level truth. No independent expert labels are reported for all 1,966 generated outputs, so Table 3 should not be read as a gold semantic benchmark.

## 25. Code/data availability

The paper gives no code repository; the dataset footnote points to Kaggle. On 2026-07-16, canonical `formalmath/lean-gap` metadata reported version 7, a small ZIP, files including `Formal/`, `manifest.jsonl`, `stats.json`, and `checksums`, and a subscription/account gate. License text permits non-commercial research/education. The source textbook scans and complete reconstruction pipeline are not distributed.

## 26. Reproduction difficulty

Medium-high. The released data and pinned Lean/Mathlib make elaboration replay feasible after Kaggle access, but OCR/API history, human review provenance, exact model snapshots/prompts, Codex retry budget, and closed-model costs are incomplete.

## 27. Strongest contribution

A genuinely useful graduate-level, human-reviewed statement corpus plus a clear demonstration that compilation success and semantic faithfulness diverge sharply.

## 28. Strongest limitation

The headline 1,966-exercise model comparison conflates statement generation, compiler feedback, and semantic judging under unequal budgets; it is not a clean agent or generalization benchmark.

## 29. Claims not supported by experiments

- “Scalable” is shown for 430 reviewed statements, not a completed 1,966-item release or proof corpus.
- Codex's 95.5% cannot establish a model/architecture advantage because retry and budget details are unmatched.
- The LLM judge cannot establish absolute semantic faithfulness.
- The dataset does not support claims about proof completion: most statements contain `sorry`.

## 30. Direct implication for my project

Lean-GAP is the best near-term source for P07 semantic evaluation and P02 statement/IR work, provided we use its reviewed subset with a chapter/source split and report textbook contamination. It also supplies realistic failure examples for P10. It is not evidence that an agent is necessary.

## 31. Possible reusable implementation

Reuse the contributor/maintainer review contract, manifest/checksum format, C1-C11 static checks, and pinned Lean container. Build an independent 72-hour pilot around 430 reviewed items; keep Codex-like compiler retry as a separate baseline, never merge it with single-shot results.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | medium | Provides realistic statement failures but no learned repair method. |
| P02 Sketch2Lean-IR | high | Direct statement formalization corpus and AST/statement targets. |
| P03 LeanSpec-Critic | high | Human-reviewed faithfulness labels and LLM judge baseline. |
| P04 ProvableForm | medium | Statements only, not proof-aware faith gate. |
| P05 AdaRetrieve | low | No retrieval/router. |
| P06 PatchMem | low | No memory study. |
| P07 DynAlignBench | critical | Direct benchmark/data contribution; must add independent split and richer semantics. |
| P08 LemmaMiner | low | No lemma mining. |
| P09 RepoCoherence | medium | Exercise-level only; project-level coherence remains open. |
| P10 AgentEvalLean | high | Strong semantic and compiler baselines, though no trajectory contract. |

## 33. One experiment this paper makes necessary

On the 430 reviewed items, create chapter-held-out and source-hash-held-out splits. Compare single-shot, compiler-retry, and retrieval/AST-sketch systems with identical model/token/compiler budgets. Evaluate both elaboration and expert semantic labels; audit `sorry`, vacuity, missing definitions, and wrong-hypothesis failures separately.

## 34. Questions or contradictions requiring cross-paper checking

1. Can P0035 BPF improve over the Opus judge on Lean-GAP's reviewed subset?
2. How much of P02's gain is AST representation versus more compiler retries?
3. Does the Kaggle version-7 manifest pin exactly the paper's 430 revision?
4. What retry/token/compiler budget would make Codex comparable to a single-agent iterative baseline?
5. How many failures are due to missing Mathlib definitions versus model semantic misunderstanding?

