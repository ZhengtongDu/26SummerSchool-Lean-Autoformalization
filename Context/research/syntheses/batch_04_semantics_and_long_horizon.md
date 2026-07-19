# Batch 04 Synthesis: Statement Semantics to Long-Horizon Systems

Papers: P0010 FormalAlign, P0035 BPF/Faithfulness Gap, P0028 Lean-GAP, P0033 M2F, P0018 LeanMarathon. All five were read from the actual PDF with the installed `read-paper` skill; repositories/datasets were audited separately.

## Executive comparison

| Paper | Unit of work | Central claim | Semantic contract | Verifier role | Model/system budget | Strongest evidence | Fatal caveat |
|---|---|---|---|---|---:|---|---|
| P0010 FormalAlign | NL/Lean statement pair | Learned alignment score | Six synthetic corruptions + 80 human items | Data validity/filter only | 8x A100 fine-tune; inference unreported | Component ablations, high precision | Natural-error validity and code release are weak |
| P0035 BPF | NL/Lean statement + probes | Bidirectional entailment fingerprint | Controlled drift + 384 wild expert pairs | Core entailment oracle, 30s/probe | 8-32 probes; hardware/tokens absent | Wild agreement and cost/accuracy ablation | Dataset unavailable; size mismatch; incomplete oracle |
| P0028 Lean-GAP | Graduate-algebra statement | Human-reviewed dataset and pipeline | Contributor + maintainer sign-off | CI hard gate; compiler-loop reference | 165.2 open-model GPU hours; API costs absent | 430 reviewed statements, exact Lean/Mathlib | No split/contamination; Codex budget unmatched |
| P0033 M2F | Document -> Lean project | Project compilation + local proof repair | Provenance-linked expert inclusion gate | Strict patch accept/revert | ~489M long-form Stage-2 tokens plus other stages | 241 files/4,116 decls/875 holes | Agent implementation absent; baselines unmatched |
| P0018 LeanMarathon | Research paper + proof DAG | Durable four-agent long-horizon formalization | Role-scoped review/audits; CI | PR/CI gate and goal diagnostics | 1.349B tokens, ~$1,070 equivalent | Public orchestrator and three zero-sorry artifacts | No equal-budget causal agent ablation; semantic fake-model failure |

## Problem definitions are nested, not interchangeable

The five papers form a hierarchy:

`pair scoring -> probe-based statement checking -> reviewed statement corpus -> project compilation/repair -> research-proof orchestration`.

Success at a later layer does not subsume earlier semantic correctness. M2F and LeanMarathon can produce zero-error/zero-`sorry` projects while still requiring human source checks; LeanMarathon's unit-distance failure directly shows a CI-passing but meaningless formal model. Conversely, FormalAlign/BPF cannot establish project buildability or prove anything.

This distinction invalidates any proposal that uses one metric as a universal endpoint. Every pilot must declare separately:

- elaboration correctness;
- statement-source faithfulness;
- proof completion;
- project coherence;
- cost/trajectory quality.

## Assumptions

FormalAlign assumes that synthetic token/structure perturbations approximate semantic drift and that hidden-state similarity transfers to natural errors. BPF assumes a sufficiently rich, correctly labeled probe family and a complete-enough entailment oracle; Theorem 4.2's closure condition is much stronger than ordinary finite probe coverage. Lean-GAP assumes mathematician review is the reference and makes no automated-certification claim. M2F assumes fixed deterministic environment `E`, source-span provenance, and strict local monotonicity. LeanMarathon assumes canonical terminal targets, a usable source proof, and enough Mathlib prerequisites for an honest blueprint.

The most consequential assumption is library coverage. Lean-GAP observes universally failed advanced items; M2F finds an inconsistent FATE-H statement; LeanMarathon's unit-distance run collapses when prerequisites are absent. Library absence must therefore be a first-class failure class, not attributed to agent weakness.

## Data and splits

- FormalAlign: training and tests are public benchmark derivatives with no source-level deduplication report. Threshold selection contaminates the 80-item human sample.
- BPF: controlled and wild splits are described, but no downloadable item manifest was available; Table 1 totals 2,132 rather than 2,183.
- Lean-GAP: the 430 reviewed statements are the only defensible semantic gold subset; all 1,966 source exercises are a generation corpus, not an expert-labeled semantic test.
- M2F: three source corpora and FATE-H are target collections, not random splits; the statement audit filters the evaluation population.
- LeanMarathon: three distinct runs are case studies, not repeated trials. The failed earlier Erdos-Graham run informed redesign on the same target.

None of these papers supplies a clean train/calibration/test natural-error benchmark with contamination audit, exact source hashes, expert adjudication, and equal-budget agent trajectories. That remains a real gap, but P07 must be scoped as this stricter artifact rather than “a new alignment benchmark.”

## Model strength and budgets

Comparisons across papers are not meaningful without normalization. FormalAlign fine-tunes Mistral-7B; BPF uses unnamed strong instruction models and an expensive theorem oracle; Lean-GAP mixes five single-shot models with an iterative GPT-5 Codex reference; M2F uses an unidentified Codex model at high reasoning; LeanMarathon uses GPT-5.5 xhigh with hundreds of millions of tokens.

No paper demonstrates that a multi-agent architecture beats a single-agent iterative baseline at the same base model, token budget, compiler calls, wall-clock, temperature, and retry policy. This is the central opening for P10, but only as a rigorous negative/causal evaluation paper, not another role-based system.

## Evaluation contracts

| Contract | What it can establish | What it cannot establish |
|---|---|---|
| Typecheck/elaboration | Syntax, types, environment compatibility | Source meaning or mathematical importance |
| `sorry`-free proof | A theorem follows from the formal assumptions | That formal assumptions/conclusion match the source |
| Learned similarity/judge | Cheap ranking signal on sampled labels | Logical equivalence/certificate |
| Probe entailment | Evidence against specified drift under oracle/probe assumptions | Convention/source drift outside probe support |
| Expert source audit | Human judgment of correspondence | Scalable automated gate or reproducibility without ledger |
| Project build | Cross-file coherence at one revision | Semantic correctness or future-library robustness |
| Trajectory/cost log | Agent behavior and resource accounting | Architecture causality without matched controls |

## Contradictory evidence

1. FormalAlign/BPF headline “alignment” gains coexist with modest human agreement, synthetic distribution dependence, and absent releases.
2. Lean-GAP's Codex 95.5% elaboration still has only 51.2% “faithful” under an imperfect LLM judge; elaboration and semantics sharply diverge.
3. M2F reports 100% on 875 audited holes, but audit failures are excluded and external baselines lack matched compute.
4. LeanMarathon completes seven targets yet its own unit-distance run constructs a meaningless typechecking model.
5. More agents/retries correlate with success, but no paper separates architecture from base model and budget.

## Immediate project implications

- **P01:** original generic local compiler repair is no-go; M2F directly occupies it. Only a controlled edit-representation study survives.
- **P03:** standalone critic is no-go; FormalAlign and BPF cover the claim.
- **P06:** generic persistent repair memory is heavily threatened by LeanMarathon's blueprint/Git/issue memory and M2F logs.
- **P07:** “new semantic benchmark” is too broad. A viable paper must release natural multi-generator errors, exact pins, calibration/test separation, and expert adjudication that current releases lack.
- **P09:** generic repo coherence is directly covered by M2F/LeanMarathon.
- **P10:** strongest remaining direction, but only if it is a matched-budget causal evaluation with required no-memory/no-retrieval/no-reviewer and single-agent controls.

## Open gaps that survived

1. A public, content-addressed natural-error benchmark connecting source faithfulness, compilation, proofability, and project outcomes.
2. Equal-budget architecture evaluation on paired targets with full trajectory failure taxonomy.
3. Cheap-to-expensive semantic cascade: static checks/contrastive score -> LLM judge -> bounded proof probes -> human review.
4. Explicit separation of library absence, model inability, semantic drift, and stopping failure.
5. Representation-level causal study for localized repairs or AST/sketch IR, rather than another repair loop.

## Batch decision

Do not launch the original P01, P03, P06, or P09 as main projects. Preserve P02 as a conditional statement/IR experiment, P05 pending retrieval papers, P07 as a sharply redefined open benchmark pilot, and P10 as the leading evaluation methodology. The three pilot contracts should be complementary: representation (P02-like), retrieval/repair under a simple iterative architecture, and semantic/agent evaluation (P07/P10-like).

