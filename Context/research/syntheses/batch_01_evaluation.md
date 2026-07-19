# Batch 01 Synthesis: Evaluation from Surface Robustness to Repository Reality

本批论文：P0011 Surface/Paraphrase Sensitivity、P0015 MathlibPR、P0016 SorryDB、P0017 Minimal Agent、P0036 Signal-Coverage Matrix、P0039 VeriSoftBench。六篇均从实际 PDF 读取；图表与关键附录页经过 `read-paper` skill 的文本抽取和目视核验。代码、数据和版本信息在各篇 `reproduction.md` 中单独审计。

## Executive comparison

| Paper | Problem unit | Data/provenance | Main signal | Reported budget | Strongest result | Main validity caveat |
|---|---|---|---|---|---|---|
| P0011 | NL paraphrase -> paired Lean signatures | 60 deterministic rules over ProofNet#/miniF2F | compile + BEq+ + GTED | 7 models, temp 0; 2,048 output cap for open models | compile-both pairs mostly equivalent; errors are dataset-specific | BEq+ incomplete; anonymous code inaccessible; no exact environment |
| P0036 | NL -> Lean signature cell | ProofNet# 186 + miniF2F 244 | elaborator x semantic judge TS/SO/TO/BF | roughly 4 LLM calls, K=3, 60s elaboration | 23/61 TO -> TS for all three feedback methods; $R^2=0.957$ | judge disagreement, two gold bugs, no released data/code |
| P0017 | theorem proof in Lean file | Putnam/FATE/LeanCat; 100-task ablation subset | compiler + anti-cheat reviewer + memory | 50 iterations, 32k thinking; proprietary search | Putnam 54.7%, FATE-M 98.0%, LeanCat 59.0% pass@1 | external baselines/budgets and formal environment not matched |
| P0016 | one real repository `sorry` | 5,663 SorryDB-2601 tasks, 1,000 evaluation tasks | exact one-hole project verification | pass@32 vs up to 16 feedback iterations | Gemini Flash agentic 30.3%, union 35.7% | model/tool/token budgets incomparable; task revisions dynamic |
| P0039 | repository-scale proof obligation | 500 tasks from 23 formal-methods repos | Lean compiler with curated/full context | pass@8 + 3 repairs, 300s/candidate | Gemini 41.0% curated / 34.8% full; transitive dependency $r=-0.359$ | curated context is gold-proof oracle; full context truncates heavily |
| P0015 | build-passing PR merge readiness | 15,895 Mathlib4 snapshots, 3,687 within-PR pairs | historical maintainer label + JSON review | full models; 500/500 fresh agent subsets | best prompt Stage-3 balanced accuracy 36%; Codex NMR recall 12% | labels mix technical and social outcomes; agents not full-benchmark |

The ordering is intentional: the batch moves from robustness of a single statement surface, through explicit type/semantic cells, proof agents and real `sorry` holes, to repository-scale dependencies and finally post-build library governance. A success signal at one layer cannot substitute for a contract at another.

## 1. Problem definitions are orthogonal

The six units form several axes rather than a single ladder:

1. **Input perturbation (P0011):** hold mathematical intent fixed and vary wording. The object is a *pair* of generated statements.
2. **Statement diagnostics (P0036):** compare one generated signature with a gold signature and separate type-surface failure from semantic failure.
3. **Proof generation (P0017):** the target statement is already fixed; the agent must synthesize a complete proof and pass anti-cheat checks.
4. **Real hole completion (P0016):** fill one `sorry` inside arbitrary local proof context and preserve every other hole.
5. **Repository proof generation (P0039):** preserve project-defined abstractions and multi-hop cross-file dependencies, with context itself as an experimental variable.
6. **Library governance (P0015):** all snapshots already build; the target is a socio-technical judgment of whether a contribution belongs in Mathlib.

Consequently, “pass” means different things. P0011's pair can fail because one output does not compile even when the other is correct; P0036's TS means both elaboration and judge agreement, but proof is still `sorry`; P0017/P0016/P0039 require a verified proof; P0015's label is not kernel correctness at all.

## 2. Data, provenance, and splits

### 2.1 Frozen versus generated data

- **Strongly frozen:** P0016 pins each task to repository commit/file/position and releases SorryDB-2601 plus the 1,000-task split. P0015 releases snapshot/diff-base metadata and six stage-specific agent subsets. P0039 releases 500 task records and source repository commit metadata.
- **Rule-generated:** P0011's 60 paraphrase transformations are deterministic and interpretable, but the exact rule manifest and pair list are inaccessible. P0036 reuses existing ProofNet#/miniF2F items and generates model outputs; no item-level release was found.
- **Benchmark-derived:** P0017 evaluates public Putnam/FATE/LeanCat data and names a 100-problem ablation set, but does not freeze source commits. P0015's labels are reconstructed from historical PR/build records rather than expert re-labeling.

### 2.2 Splits and leakage

None of the six papers supplies a conventional train/dev/test natural-error split:

- P0011 and P0036 use the same benchmark families for all comparisons and calibration/interval work.
- P0017's 100-task ablation set is not declared held out from later benchmark numbers.
- P0016's 1,000 tasks are public, recent-by-`blame_date`, and intended as an evaluation snapshot, not a hidden test.
- P0039 has a 500-task evaluation corpus and a 100-task Aristotle subset with different engineering constraints.
- P0015 uses full snapshots for prompt-only models and separate 500/500 subsets for agents; stage memberships overlap substantially but are not identical.

The best available leakage controls differ: P0016 proposes temporal/goal hashing, P0015 withholds social history and network access, P0039 elides proof bodies and later lemmas, and P0011 uses deterministic rules. None audits model pretraining against all source content. P0011 explicitly acknowledges ProofNet overlap for Kimina/DeepSeek; P0017 permits web search; P0039's curated context is derived from the ground-truth proof. These are not interchangeable notions of “contamination control.”

## 3. Assumptions and validity boundaries

### 3.1 Semantic assumptions

P0011 assumes each guarded rewrite preserves meaning, then treats BEq+ failure conservatively because bidirectional proof search is incomplete. P0036 assumes Claude Opus and GTED can stand in for semantic labels; it finds 26-37 percentage-point judge gaps after elaborator feedback and two faulty gold formalizations. P0015 assumes historical acceptance is a useful proxy for merge readiness, while acknowledging abandonment and timing. P0016/P0017/P0039 assume the formal target itself is meaningful; none checks source-language faithfulness.

Thus “semantic correctness” has at least four meanings in this batch:

- pair equivalence under an incomplete proof search (P0011);
- cross-judge agreement with a gold formalization (P0036);
- maintainer acceptance history (P0015);
- kernel proof of a fixed target (P0016/P0017/P0039).

### 3.2 Context assumptions

P0017 treats whole-file context and optional search as sufficient for a theorem-level agent. P0016 treats the exact repository checkout and local goal as the work unit. P0039 shows that even a proof-used dependency closure is an oracle and that full repository context may exceed hundreds of millions of tokens. P0015 treats read-only repository inspection as evidence for review but forbids history/network shortcuts. A method that wins under one context contract cannot be claimed to win under another.

### 3.3 Gold-data assumptions

P0036 exposes two gold statement bugs that create a durable SO floor. P0015's historical labels can be technically ambiguous. P0016's `sorry` target may itself be a placeholder for an unfinished or changing design. P0011's “meaning-preserving” rules are literature-backed but not independently adjudicated at scale. Gold auditing is therefore a first-class experimental variable, not a footnote.

## 4. Budgets and model confounds

The headline numbers are not directly rankable:

- P0017 uses Claude Opus 4.5, up to 50 iterations, 32k thinking, optional LeanSearch/Tavily, and reports per-problem token costs.
- P0016 compares 32 independent samples with up to 16 feedback iterations and a Gemini tool loop; its own cost table shows large input/output and price differences.
- P0039 fixes `k=8`, `r=3`, and a 300-second compiler cap, but does not report tokens, temperature, or API cost; Goedel/Aristotle use internal loops and different subsets.
- P0036 equalizes approximate call count (`K=3` or `N=4`) but not token lengths, compiler calls, or model capacity; SAF's deterministic translator changes the surface distribution.
- P0011 uses temperature 0 and paired requests, but model snapshots, prompt lengths, and serving costs are absent.
- P0015 changes evidence stage and interface while comparing open models with remote Codex/Claude agents; agents are only on 1,000 balanced samples.

No paper demonstrates an architecture advantage at the same base model, per-task token budget, compiler-call budget, tool-call budget, wall-clock cap, temperature, retry policy, and environment. P0017's bottom-up ablation and P0036's call-matched design are useful starting points, not causal closure.

## 5. Evaluation contracts

| Contract | Establishes | Does not establish | Papers |
|---|---|---|---|
| Compile/elaborate | Lean surface/type validity | source meaning, proof completion | P0011, P0036 |
| BEq+/GTED pair score | evidence of equivalence under checker/AST assumptions | complete semantic equivalence | P0011 |
| TS/SO/TO/BF matrix | which signal stratum moved and where turnover occurred | gold correctness when reference or judge is wrong | P0036 |
| `sorry`-free theorem proof | kernel consequence of fixed target, local hole removed | target faithfulness or project mergeability | P0016, P0017, P0039 |
| Repository context success | ability to navigate a pinned project under one packaging regime | retrieval quality independent of prover quality | P0016, P0039 |
| Historical merge label | correlation with maintainer integration decisions | technical quality as a pure oracle | P0015 |
| Trajectory/cost log | resource and failure accounting | causal superiority without matched controls | P0016, P0017, P0039 |

The batch therefore supports a compositional evaluation stack: **surface -> type -> semantic -> proof -> repository -> governance**. A benchmark should report the cells it can observe and leave unobserved cells explicitly unknown.

## 6. Cross-paper conclusions

### 6.1 Compiler feedback is powerful but narrow

P0017 and P0016 show large gains from iterative compiler feedback; P0039 uses the same repair loop but still sees low success under project dependencies. P0036 explains why: feedback mostly recovers TO (23/61) and can create semantic-only turnover. P0011 finds that when both outputs compile, most pairs are already equivalent. The consistent interpretation is that compiler feedback closes surface/API errors, not semantic or repository-design errors.

### 6.2 Retrieval is conditional, not monotone

P0017's search gain is smaller than feedback/memory; P0016 gives both a search-induced hallucination and a search-assisted success; P0039 has no learned retriever and its curated/full gap leaves retrieval unmeasured. P0015's local repository inspection improves evidence access but not negative recall. Retrieval must therefore be logged as a decision (query, hit, use, cost), not credited as a generic capability.

### 6.3 Context scale is not context quality

P0039's full repository can be vastly larger yet slightly worse than curated context; analogous patterns in irrelevant files can partially compensate. P0016 requires exact local context, and P0015 restricts agents to a read-only snapshot. More context is not a treatment unless relevance, truncation, and leakage are controlled.

### 6.4 Evaluation targets expose different failure populations

P0011's ProofNet# failures are unknown Mathlib identifiers, while miniF2F failures are syntax/elaboration. P0039's failures are multi-hop local abstractions. P0016 adds project/version/partial-proof failures. P0015 adds invalid structured review outputs and severe class prior bias. A single aggregate “failure rate” would erase these populations.

### 6.5 Human or cross-model judges are not free gold

P0036's Opus/GTED disagreement, P0015's historical-label caveat, and P0011's BEq+ incompleteness all show that semantic labels need provenance, calibration, and an `unknown` state. P0017's reviewer is an anti-cheat layer, not a semantic judge. The right output is a calibrated evidence bundle, not an unconditional certificate.

## 7. Contradictions and audit flags

1. **P0016 data/results:** Table 1 lists 562 formalization tasks while Figure 2 labels 559; Table 2, Table 6, and the current README differ on Kimina accuracy. The frozen JSON and main tables need a reconciliation note.
2. **P0015 stage comparability:** agents use balanced subsets and stage memberships differ; comparing Stage 1 vs Stage 3 as a pure treatment is not guaranteed paired.
3. **P0039 Aristotle:** 69% is on 100 manually compatible tasks with same-file helpers, while the full benchmark has 500 tasks; the number is not a full-set SOTA claim.
4. **P0036 gold/judge:** two gold formalization bugs and a 26-37 pp Opus/GTED gap make the SO floor and SF gains judge-dependent.
5. **P0011 title/artifact:** queue metadata says “Surface Sensitivity,” PDF says “Characterizing Paraphrase-Induced Failures”; anonymous code endpoint returned 401, so exact rule provenance remains unverified.
6. **P0017 external comparisons:** Table 1 mixes heterogeneous reported results, proprietary models, and unpinned formal environments; “outperforms” is not a controlled causal conclusion.

## 8. Open gaps that survive the batch

1. A public, source-hashed natural-error set pairing NL intent, Lean statement, compiler outcome, proofability, repository outcome, and expert adjudication.
2. A matched-budget factorial evaluation of feedback, retrieval, memory, reviewer, typed IR, and repository context using the same base model.
3. A canonical semantic cascade: static/API checks -> calibrated learned score -> bounded proof probes -> expert review, with explicit `unknown` and judge disagreement.
4. A retrieval benchmark that measures dependency recall and query cost separately from proof success on P0039-style repositories.
5. A governance benchmark that separates technical merge blockers from abandonment/timing in P0015-style labels.
6. A robust gold-audit protocol for statement benchmarks, motivated by P0036's two errors and P0011's rule-validity assumptions.
7. Cross-version evaluation: P0016 and P0039 span many Lean/toolchain revisions, but no paper reports a controlled version-shift curve.

## 9. Immediate project implications

- **P01 BoundaryPatch:** generic compiler repair is already occupied by P0016/P0017/P0039. Only a matched edit-representation/locality study remains defensible.
- **P02 Sketch2Lean-IR:** typed IR remains conditionally viable, but P0036 SAF and P0011 surface failures require a stronger claim: fewer semantic turnovers or lower API-error cost at equal budget.
- **P03 LeanSpec-Critic:** standalone semantic critic is a collision with P0011/P0036 and related probe work; use it only as a component in a released cascade.
- **P05 AdaRetrieve:** the open gap is adaptive repository/premise routing with dependency-recall and cost accounting, not another static retriever.
- **P06 PatchMem:** persistent, verified, cross-task patch memory is not evaluated by these papers; it must beat transcript history under matched storage/retrieval cost.
- **P07 DynAlignBench:** viable only as a public multi-signal benchmark with natural errors, expert calibration/test split, exact pins, and source/governance labels; P0011/P0036/P0015 define the required strata.
- **P09 RepoCoherence:** P0015 and P0039 already supply review axes and dependency context. A new project needs a measurable coherence outcome beyond “repository available.”
- **P10 AgentEvalLean:** strongest surviving direction is a negative/causal evaluation paper: same model, same task, same budget, full trajectory and failure taxonomy across Mathlib, SorryDB, repository verification, and semantic cells.

## Batch decision

Do not launch a new generic Lean agent, generic semantic critic, or generic repository benchmark. Preserve three complementary pilots:

1. **Representation:** typed/local statement representations evaluated on P0011/P0036 TS/SO/TO/BF cells.
2. **Retrieval/repair:** adaptive context and compiler repair on P0016/P0039 with dependency recall and matched cost.
3. **Evaluation methodology:** P0015/P0017-style agent ablations with P0036/P0011 semantic safeguards and explicit governance labels.

The minimum publishable contract for the third pilot is a frozen task manifest, equal token/compiler/tool budgets, paired per-task outcomes, source/semantic labels, `unknown` handling, and released raw trajectories. Without those fields, a higher aggregate pass rate remains an architecture-and-budget anecdote rather than evidence.
