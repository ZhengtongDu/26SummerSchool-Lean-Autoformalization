# LeanSpec-MVCL-Retrieval Asset and Claim Audit

Audit date: 2026-07-16. Source repository: `../AAAI-27` (read-only for this project). The parent worktree is heavily modified; no file was changed or reverted during this audit.

## Current AAAI thesis

LeanSpec is a **two-stage mathematical retrieval encoder**, not a proof agent or semantic certificate.

- Stage 1 learns broad formal grounding from a 24k-concept Mathlib-wide dataset aligned to Mathlib `v4.28.0-rc1`. Five deterministic views of the same declaration support NL-to-Lean, Lean-to-NL, NL-to-NL, and formal-view routes.
- Stage 2 refines equivalence/near-miss sensitivity with clean MathNet `2P+1N` groups and verified NL-Lean data. Stage 1 replay limits forgetting.
- Same-declaration Lean type/signature/name-masked views are **not theorem-equivalence labels**.
- MathlibQR, MathNet-Retrieve, and MELD measure distinct relations and must not be collapsed into one universal retrieval-quality claim.

Authoritative local sources:

- `Task/APPROVED_PLAN.md`
- `Paper/PAPER_DRAFT_STATUS.md`
- `Inbox/0715_CURRENT_TASK_PROGRESS_AND_NEXT_PLAN.md`
- `Paper/figures-tables/0716_PAPER_METRIC_SNAPSHOT.csv`
- `Context/research/problem-framing/project-thesis.md`

## Frozen experimental status

- 18 core models x 13 protocols = 234 verified cells.
- 61/61 physical tasks passed; 234/234 cells passed.
- Frozen 4B winner: `s1_to_stage2_replay10_4b`.
- Success grade: **Silver**, not Gold.
- Selector used internal development data only; sealed holdout, official/test, MathlibQR, and MELD are report-only.
- Single seed remains a limitation; paired bootstrap does not establish cross-seed robustness.

### Key 4B evidence

| Model | MathlibQR raw nDCG@10 | MathNet official macro nDCG@5 | MELD expanded R@1 | Natural near-miss win | Corruption win |
|---|---:|---:|---:|---:|---:|
| Frozen | 0.4353 | 0.2866 | 0.1148 | 0.1658 | 0.8151 |
| Stage-2 `r2` | 0.3604 | 0.5062 | 0.2796 | 0.4751 | 0.8723 |
| Stage-2 extended | 0.4505 | **0.5241** | **0.3093** | **0.5104** | 0.8541 |
| Stage-1 only | **0.5251** | 0.2951 | 0.1481 | 0.1665 | 0.8350 |
| Sequential | 0.4806 | 0.4986 | 0.2852 | 0.4591 | 0.8665 |
| Replay10 | 0.5060 | 0.4979 | 0.2741 | 0.4681 | **0.8798** |
| Replay25 | 0.5210 | 0.4831 | 0.2722 | 0.4693 | 0.8756 |

Replay10 relative to `r2`: MathlibQR `+14.56pp`; MathNet `-0.83pp`; MELD `-0.56pp`; natural near-miss `-0.70pp` with a paired CI below zero; corruption `+0.75pp`. The final grade is Silver because the natural near-miss retention drop is small but statistically non-zero.

## Reusable assets

| Asset | Reuse | Constraint |
|---|---|---|
| Frozen 0.6B/4B encoders and replay10 winner | Retrieval/query embedding, candidate similarity, routing features | Keep frozen in new pilots unless a new training contract is approved |
| MathlibQR evaluation/index pipeline | Static/fixed retrieval baseline and formal-grounding diagnostic | Do not train or select on official qrels |
| MathNet positive/paired-near-miss protocol | Natural hard-negative diagnostic | Do not call all pairs formally equivalent beyond dataset contract |
| MELD evaluation | Cross-framing NL-NL diagnostic | Not a Lean or proofability benchmark |
| Controlled-corruption builder/evaluator | Cheap semantic sensitivity slice | Synthetic errors are not natural-error gold |
| Stage 1 leakage/audit scripts | Source/group/hash split controls | Preserve exact benchmark-gold closure |
| Structured Mathlib declaration views | Candidate documents and retrieval features | Deterministic same-declaration views only |
| Existing cache/results manifests | Reproducible baselines and cost avoidance | Reuse only when protocol/checkpoint/data hashes match |

## Claims that new work must not make

1. First Lean retrieval, first contrastive retrieval, first multi-view encoder, or first structure-aware retriever.
2. Deterministic views of one declaration prove theorem equivalence.
3. Retrieval score is a semantic-faithfulness certificate.
4. Embedding improvement implies proof success or agent architecture improvement.
5. One seed plus bootstrap is multi-seed robustness.
6. Test/official performance selected the recipe.

## Candidate-project separation

| Project | LeanSpec relation | AAAI differentiation requirement |
|---|---|---|
| P01 BoundaryPatch | Optional embedding for patch/example retrieval | Main variable must be edit representation/repair contract, not another encoder |
| P02 Sketch2Lean-IR | Can encode NL/sketch/Lean candidates | Claim must concern compile-boundary representation causality |
| P03 LeanSpec-Critic | Highest asset reuse but fatal overlap with AAAI semantics narrative plus FormalRx/BPF | No standalone project; only frozen cheap prefilter/routing ablation |
| P04 ProvableForm | Natural frozen candidate reranker feature | Endpoint must be fixed-prover proofability after independent faithfulness gate |
| P05 AdaRetrieve | Best fit: frozen encoder can parameterize routing/query actions | Claim must be when/what/how much to retrieve under fixed budgets |
| P06 PatchMem | Encoder can retrieve prior verified patches | Must show chronological/cross-version replay causality, not representation quality |
| P07 DynAlignBench | Corruption and near-miss protocols are useful baselines | Benchmark must add natural errors, versions, semantics, cost, and trajectories |
| P08 LemmaMiner | Encoder can cluster repeated failures/lemmas | Must validate multi-task lemma reuse mechanically |
| P09 RepoCoherence | Limited direct reuse | Must not be packaged as a retrieval extension |
| P10 AgentEvalLean | Frozen LeanSpec is one retrieval component | Main paper is architecture attribution; hold base model/encoder constant |

## Recommendation

Treat LeanSpec as a **frozen experimental instrument** in the ICLR project. P05/P10 can reuse it without weakening AAAI separation: the new independent variable is retrieval policy or agent architecture, while LeanSpec remains one fixed retriever/feature. Any new training on FormalRx/agent trajectories should require a separate approval because it risks merging the AAAI representation contribution into the ICLR claim and invalidating the clean causal baseline.
