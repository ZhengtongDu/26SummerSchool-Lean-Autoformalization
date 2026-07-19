# Paper Packaging Decision

## Recommended main paper

**Causal Evaluation of Lean Agents Under Fixed Budgets (P10).** The contribution is an evaluation protocol and empirical finding, not a new agent topology: under a frozen Lean/Mathlib/task contract, measure the marginal effect of compiler feedback, retrieval, verified memory, reviewer, and parallelism with the same base model and budgets. The paper must be willing to report null or negative effects. OpenProver, A Minimal Agent, APOLLO, LeanMarathon, M2F and Numina are architecture foils; none supplies the full matched-budget causal contract (E020, E025, E030, E034).

## Companion or alternative

**Primary alternative: AdaRetrieve (P05).** If the router pilot shows a reproducible cost/success frontier, package a second paper around retrieval granularity, abstention and version-aware routing. It must compare local premise, global premise group, graph expansion, repository context and no retrieval with a fixed prover (E021-E026, E035).

**Representation companion: Sketch2Lean-IR (P02).** This is a compact workshop or paper component if typed sketches reduce API errors without increasing semantic-only errors. It should not become a second general autoformalization system. P02 can share the semantic benchmark and trajectory schema with P10.

**Benchmark companion: DynAlignBench (P07).** Package separately only if a released v0.1 artifact contains source hashes, licenses, exact environments, natural and controlled errors, source-group/time splits, expert labels, TS/SO/TO/BF cells, proofability and cost traces. A benchmark-only paper needs a demonstrated ranking reversal or a clear failure of current metrics.

## Stopped projects

- **P03 LeanSpec-Critic:** stop as a standalone project; FormalAlign, BPF, Signal-Coverage and FormalRx occupy the central claim.
- **P09 RepoCoherence:** stop in broad form; M2F, LeanMarathon, MathlibPR and VeriSoftBench already demonstrate the capability without a sharp independent endpoint.
- **P01 BoundaryPatch:** stop as generic repair; retain only as a representation/locality ablation inside P02 or P10.
- **P06 PatchMem:** stop as generic memory; retain as one verified-memory factor after P10/P05 establishes the bottleneck.
- **P08 LemmaMiner:** reserve until Formal Conjectures, Beyond the Library and MathlibLemma are fully audited.

## One-paper boundary

The one-paper route is P10 with three task strata: statement semantics, real proof holes and repository-scale theorem proof. P02 is a representation factor; P05 is a retrieval factor. Do not claim three independent methods. The paper outline is: (1) motivation and audit of uncontrolled comparisons; (2) unified state/action/budget contract; (3) task and semantic benchmark construction; (4) factorial protocol; (5) results and paired effects; (6) failure taxonomy and cost curves; (7) limitations and reproducibility artifact.

## Two-paper boundary

If resources permit a second paper, split after the pilot:

1. **Agent science paper:** P10, using the full causal protocol and repository/semantic strata.
2. **Representation or retrieval paper:** choose P02 if typed sketches win, otherwise P05 if adaptive routing wins. Reuse the same frozen benchmark but keep hypotheses, baselines and primary metrics separate.

Never split by writing one paper on an agent topology and another on the same ablation table; that would duplicate the contribution.

## Strongest reviewer objections and answers

| Objection | Required answer |
|---|---|
| “This is only a benchmark.” | Release a causal intervention protocol, paired effects, negative results and reusable harness; show at least one ranking or cost conclusion that current papers cannot support. |
| “The stronger model simply wins.” | Same base model and matched token/compiler/tool/wall-clock budgets; rerun every baseline under the same endpoint. |
| “Compiler pass is not semantic truth.” | Use P0011/P0036 cells, expert audit, source-group split and explicit unknown/judge disagreement. |
| “Retrieval/memory are underpowered.” | Include strongest public fixed retrievers and verified-memory foils, plus an oracle upper bound and cost accounting. |
| “Results are benchmark-specific.” | Stratify by statement complexity, dependency depth, repository, Lean revision and source type; hold out time/repository groups. |
| “No method novelty.” | Make the claim about causal measurement and reliable engineering conclusions, not a new multi-agent diagram. |

## Required evidence before submission

The main paper is not ready for result freeze until: three pilots pass their contract gates; all trajectories are content-addressed; benchmark licenses and exact revisions are recorded; paired confidence intervals and success-set overlap are computed; semantic labels have an independent audit; and all advertised baselines run under the same budget. The result-freeze condition is defined in `Context/research/roadmap/ICLR_ROADMAP.md`.
