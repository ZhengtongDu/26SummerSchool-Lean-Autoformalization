# P0017 - A Minimal Agent for Automated Theorem Proving

> Evidence basis: arXiv:2602.24273v3 PDF, 45 pages, SHA-256 `ef73030c7513cc930fc80a0fa58c7912204656b10e132e848974236d2008bce3`, downloaded and visually audited on 2026-07-16. Existing `../ReadPaper` notes were used only as navigation; every factual claim below was rechecked against the PDF. Code, datasets, and supplements are audited separately in `reproduction.md`.

## Personal assessment

This is the strongest direct novelty threat to any proposal whose contribution is merely "a Lean agent with feedback, memory, retrieval, and a reviewer." Its scientific value is the deliberately small scaffold and bottom-up ablation, not a new proving model. It supports P10's motivation, but also means P10 must improve the evaluation contract: same model, matched token/compiler-call/wall-clock budgets, paired task-level outcomes, and explicit no-memory/no-retrieval/no-reviewer controls.

![AxProverBase architecture](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0017-minimal-agent/figures/figure-1-p001.png)

## 1. Citation and version

Borja Requena, Austin Letson, Krystian Nowakowski, Izan Beltran-Ferreiro, and Leopoldo Sarra. **A Minimal Agent for Automated Theorem Proving.** arXiv:2602.24273v3, updated 2026-05-14; first submitted 2026-02-27. PDF header and arXiv metadata agree. Primary source: <https://arxiv.org/abs/2602.24273>.

## 2. Publication status

Accepted conference paper at ICML 2026 (PDF p.1 footer). This corrects the master index's generic `arXiv/preprint` status.

## 3. Problem definition

Given a Lean file containing a target theorem with an incomplete proof, generate a complete proof that compiles, preserves the theorem statement, contains no `sorry`/`admit`, adds no disallowed axioms, and passes an additional cheating review. The research question is which minimal components account for agentic theorem-proving gains (Sections 1, 3, and 4).

## 4. Why the problem matters

Current theorem provers combine specialized training, recursive decomposition, retrieval, and bespoke infrastructure, making architectural gains hard to separate from base-model gains and making systems expensive to adopt. A moving, minimal baseline can expose whether a claimed component beats a strong generic LLM plus compiler loop (Section 1, pp.1-2).

## 5. Inputs and outputs

- **Input:** target theorem plus its surrounding Lean file/context; prior attempts or a summarized memory; optional LeanSearch and web-search results (Section 3, pp.3-4).
- **Output:** proposed Lean code completing the target theorem. A run ends in a reviewer-approved proof or failure after the iteration budget (Sections 3 and 4.1).

## 6. Formalization granularity

Theorem-level, whole-proof generation with iterative full-code refinement. It is not statement autoformalization and does not translate natural language. LeanCat evaluation explicitly uses only formal statements, not natural-language descriptions (Section 4.3, p.6).

## 7. Lean/Mathlib version

The proposer system prompt states **Lean 4.24** (Appendix B.1, PDF p.17 / extracted text line 1500). The paper does not report one exact Mathlib commit or release for the benchmark runs. It claims applicability across versions, but that is not a substitute for an experiment revision.

## 8. Dataset construction

- Ablations use 100 randomly selected PutnamBench problems, enumerated in Appendix D/Table 3 (pp.39-41).
- Final evaluation uses PutnamBench, FATE-M/H/X, and LeanCat (Section 4.3; Table 1, p.7).
- The paper did not construct these benchmarks. It does not report the exact source commit for any benchmark checkout.

## 9. Train/dev/test split

No model training is performed. There is no train/dev split. The 100-problem Putnam subset is an ablation set, but the paper does not state that those 100 items were excluded from the later full PutnamBench evaluation; therefore it is not a held-out development/test separation. Final benchmark evaluations use the datasets' formal statements (Section 4 and Appendix D).

## 10. Contamination controls

No training-data contamination audit is reported. Randomly limiting architecture ablations to 100 Putnam problems is described as reducing cost and overfitting, but it neither establishes a temporal cutoff nor prevents proprietary models from having seen benchmark statements or proofs (Section 4, p.4). Web search is enabled, so a pilot must also log and constrain retrieval leakage.

## 11. Method

AxProverBase has a proposer, review system, memory, and optional tools. The proposer emits a complete proof; Lean compilation and reviewer feedback feed the next iteration; memory supplies condensed experience; one round of parallel tool calls can precede each proposal (Section 3; Figure 1, p.1).

## 12. Agent state, actions, observations and tools

- **State:** theorem/file context, current proof candidate, compiler/reviewer feedback, and either recent attempt history or self-managed notes.
- **Actions:** call LeanSearch and/or Tavily once in parallel, reason, emit revised Lean code, and update memory.
- **Observations:** build errors, goal states at remaining `sorry` locations, reviewer approval/objections, and tool results.
- **Tools:** custom LeanSearch deployment, Tavily web search, Lean compiler/build, LeanInteract goal extraction (Section 3; Appendix B prompts).

## 13. Retrieval component

LeanSearch retrieves Mathlib premises using vector embeddings; Tavily retrieves informal proof strategies. Tools are optional and limited to one parallel call round before each proposal (Section 3, p.3). Retrieval quality, recall, query count, and repeated-query rate are not reported.

## 14. Verifier/compiler feedback

The compiler returns build errors. If code compiles but contains `sorry`/`admit`, LeanInteract extracts goal states for those locations. Deterministic checks reject extra axioms and suggestion tactics such as `apply?`; an LLM reviewer then checks statement preservation and cheating not covered by the deterministic filters (Section 3, pp.3-4; Appendix B.3, pp.20-21).

## 15. Memory

Three variants are studied: none; the most recent $n$ complete attempts (with $n=1$ for immediate feedback and $n=5$ for longer history); and self-managed context, where an LLM maintains a concise lab-notebook-style summary. Self-managed context is selected for the final system (Sections 3 and 4.1).

## 16. Search/planning

The proposer is a ReAct-style whole-proof agent. There is no explicit tree search or learned planner. Planning remains in the base model's reasoning and the iterative revision loop; no structured subgoal decomposition is added (Sections 2.1 and 3).

## 17. Reward or selection signal

No learning reward is used. Selection is binary acceptance by compiler plus reviewer. Iterative compute is capped by maximum iterations; `pass@k` is reserved for independent runs and is explicitly distinguished from iterations within one run (Section 4.1, p.5).

## 18. Baselines

Internal baselines are single-shot LLM pass@k, compiler feedback with one-attempt memory, five-attempt history, self-reflection memory, and the full system with tools (Figure 2, p.5). Base models include Gemini 3 Flash/Pro and Claude Sonnet/Opus 4.5 (Figure 3, p.6). Table 1 compares against DeepSeek-Prover-V2, Goedel-Prover-V2, Kimina, Seed-Prover 1.5, REAL-Prover, Ax-Prover, Hilbert, and a Claude single-shot result, mostly copied from their papers rather than uniformly rerun.

## 19. Metrics

Success/pass rate, pass@1/pass@k, success versus iteration, 95% confidence intervals, standard error across runs, maximum/average tokens per problem, input/output token share, estimated dollar cost, and first-error taxonomy (Sections 4.1-4.3; Appendices E-F). Wall-clock time and compiler-call count are not reported as primary metrics.

## 20. Main quantitative results

With Claude Opus 4.5, 32k thinking budget, and 50 iterations, AxProverBase reports 54.7% PutnamBench, 98.0% FATE-M, 66.0% FATE-H, 24.0% FATE-X, and 59.0% LeanCat, all pass@1 (Table 1, p.7). PutnamBench uses maximum 4.2M and average 1.4M tokens/problem; the average reported cost across datasets is $12.6/problem (Section 4.3; Appendix F/Table 4, pp.43-45).

![Main benchmark table](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0017-minimal-agent/figures/figure-2-p005.png)

## 21. Ablations

Compiler feedback gives the largest gain; memory gives the second largest; search adds a smaller gain (Figure 2, p.5). Compared with five-attempt history, self-managed context proves about 7% more theorems on average, costs about 20% less in total (10% less at equal iterations), and has about half the run-to-run dispersion (Section 4.1). Ablations use Opus 4.5 with 10k thinking; component variants average two runs, the full system three, while single-shot pass@k uses 50 independent samples (Figure 2 caption).

## 22. Cost and compute

The final system uses at most 50 iterations and a 32k thinking budget per proposal. Appendix F reports token distributions and maxima but not GPU/TPU hardware, total wall-clock time, concurrency, compiler-call latency, or API snapshot. Putnam comparison against Hilbert uses different accounting sources and experimental environments; the "two orders of magnitude" claim is informative but not a controlled cost experiment (Appendix F.1, pp.43-44).

## 23. Failure taxonomy

Appendix E defines bad import, name error, `sorry` remains, syntax error, tactic failure, and unsolved goals. From feedback-only to full system, name errors fall from 13% to 7% (53% fewer in absolute count), syntax errors fall 26%, while the error mix shifts toward unsolved goals (about 27% to 36%). Gemini Flash/Pro have bad imports in 56%/33% of failed attempts versus about 1%/0.4% for Claude Sonnet/Opus (Appendix E; Figures 4-5, pp.40-43).

![Ablation error taxonomy](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0017-minimal-agent/figures/figure-4-p042.png)

## 24. Semantic-faithfulness evaluation

None. The reviewer checks statement preservation, not whether the already-formal target faithfully represents an intended natural-language theorem. The paper explicitly identifies this limitation in Section 5 (p.8). This result must not be used as evidence that successful proofs imply correct autoformalization.

## 25. Code/data availability

The paper links `Axiomatic-AI/ax-prover-base`. Independent access on 2026-07-16 found an AGPL-3.0 repository at HEAD `822d598c8fb2c99e694bc88de0eb89391e7f1a88` and tag `v0.1.1` at `9a964226a8fb7227e0cc8df6b0fd6ae45dbc0d2d`. The paper does not identify the exact experiment commit. Benchmark data are external; no frozen benchmark bundle or result trajectories are included as a paper-specific artifact. See `reproduction.md`.

## 26. Reproduction difficulty

**Medium-high.** The core loop and prompts are open, but exact reproduction needs paid proprietary models, Tavily, a LeanSearch deployment, unspecified Mathlib/benchmark revisions, and unreported decoding/runtime details. Current repository HEAD postdates the paper and includes material verifier changes, so HEAD is not evidence of the exact paper implementation.

## 27. Strongest contribution

A simple, modular moving baseline with a credible bottom-up component study showing that compiler feedback and memory dominate the smaller retrieval gain (Sections 3-4; Figure 2).

## 28. Strongest limitation

Component comparisons are not a fully fixed-budget causal evaluation: context length and token cost change with memory, search adds calls, and external baselines are not uniformly rerun. The base model is also a strong proprietary confound.

## 29. Claims not supported by experiments

- "Vastly outperforms all non-agentic provers" is based on heterogeneous reported numbers, not same-version/same-budget reruns (Table 1 caption).
- General applicability to different Lean/Mathlib versions is plausible because there is no fine-tuning, but no cross-version robustness experiment is reported (Section 4.3).
- The LLM reviewer is described as a safety layer, but reviewer false-positive/false-negative rates and adversarial bypass coverage are not evaluated.
- Practical research usefulness is inferred from FATE/LeanCat solve rates; no developer study or merged-contribution outcome is measured.

## 30. Direct implication for my project

P10/AgentEvalLean remains viable only as **causal evaluation under a stricter matched-budget contract**, not as another minimal agent. P05 must compare adaptive retrieval against this one-round fixed retrieval baseline. P06 must distinguish replayable verified patch memory from this free-text self-managed context. P07 should incorporate its cost and trajectory fields while adding version and semantic controls absent here.

## 31. Possible reusable implementation

Reuse the proposer/compiler/reviewer/memory interfaces, prompt suite, first-error taxonomy, and experiment configuration structure. Replace proprietary search with a frozen local index; add per-task trajectory JSONL, compiler-call counters, tool-query deduplication, and semantic audit hooks.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---|---|
| P01 BoundaryPatch | Medium | Iterative compiler repair exists, but edits are full-proof rewrites rather than typed local patches. |
| P02 Sketch2Lean-IR | Low | No structured IR or statement generation. |
| P03 LeanSpec-Critic | Low | Reviewer is anti-cheating/statement-preservation, not semantic faithfulness. |
| P04 ProvableForm | Low | Target statement is fixed; no statement candidate selection. |
| P05 AdaRetrieve | Medium-high | Retrieval is an agent action and is ablated, but routing/budget adaptation is absent. |
| P06 PatchMem | High adjacency | Memory is central, but free-text and per-problem rather than persistent verified patches. |
| P07 DynAlignBench | Medium | Cross-domain/cost reporting exists, but no unified repo/PR/semantic contract. |
| P08 LemmaMiner | Low | No cross-task missing-lemma mining. |
| P09 RepoCoherence | Low-medium | Full file context is used, but project coherence is not evaluated. |
| P10 AgentEvalLean | **High** | Direct closest work for component ablation; P10 needs stronger controls and broader settings. |

## 33. One experiment this paper makes necessary

Run a paired $2^4$ or fractional-factorial ablation of feedback, retrieval, memory, and reviewer on the **same base model, same per-task token budget, same maximum compiler calls, same temperature/retry policy, and matched wall-clock cap**. Include single-shot and single-agent iterative controls; report task-level McNemar/bootstrap intervals, success-set overlap, pass rate, tokens, compiler calls, tool calls, repeated queries, invalid calls, loops, and stopping failures.

## 34. Questions or contradictions requiring cross-paper checking

1. SorryDB (P0016, Table 2/Figure 3) independently supports feedback efficiency, but its 16 iterative calls are not token-matched to pass@32; do the gains survive equal total tokens?
2. VeriSoftBench (P0039, Table 3) shows specialized Mathlib provers transfer poorly to repository verification. Does AxProverBase retain its advantage on a frozen repository-context benchmark?
3. MathlibPR (P0015, Table 2) shows repository-scanning agents barely detect negative merge-readiness labels. The agent advantage is task-dependent, not a general property of repository access.
4. The Signal-Coverage Matrix (P0036, Equation 1/Table 5) and P0011 show compile success is distinct from semantics. How should a proof-agent benchmark prevent target-statement quality from being silently assumed?
5. Exact paper code revision, Mathlib commit, model decoding parameters, and full trajectories remain unresolved.
