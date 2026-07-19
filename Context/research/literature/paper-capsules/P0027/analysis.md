# P0027 - Combining Textual and Structural Information for Premise Selection in Lean

> Evidence basis: arXiv:2510.23637v2 PDF, downloaded and visually audited on 2026-07-16. PDF SHA-256: `f9fb8649762fb15d7ce924c0bd4ebcd7c5d217d912d98df3d6bc53fe81be4fbc`. The paper is an 8-page NeurIPS 2025 MATH-AI workshop paper; all figures and metrics below refer to this v2.

## Personal assessment

P0027 is a useful, compact test of whether dependency structure adds value to a text retriever. Its RGCN propagates typed Lean references over premise-premise and state-premise edges while retaining ReProver's ByT5 encoder, and the headline gains are clear on the LeanDojo random split. The important caveat is unusually explicit: removing context or premise graph edges sometimes improves Recall@10, so the improvement cannot be causally assigned to graph message passing without matching loss, sampling, and ensemble choices. This is a baseline for P05, not evidence that graph retrieval is automatically complementary to adaptive routing.

## 1. Citation and version

Job Petrovčič, David Narváez, and Ljupčo Todorovski. *Combining Textual and Structural Information for Premise Selection in Lean*. arXiv:2510.23637v2 [cs.LG], 28 November 2025. Published in the NeurIPS 2025 Workshop: MATH-AI. The inspected file is v2.

## 2. Publication status

The PDF identifies a workshop paper rather than a main-track NeurIPS publication. It reports a complete method, random-split retrieval experiment, ablations, and training appendix, but no end-to-end proof completion study.

## 3. Problem definition

Given a Lean proof state, rank library premises likely to be used by the next tactic. Text-only dual encoders treat every premise independently; the paper augments them with a heterogeneous directed dependency graph containing state-premise and premise-premise references, then learns graph-refined state and premise embeddings for retrieval.

## 4. Why the problem matters

Formal libraries are not bags of unrelated theorem strings. Definitions, theorem signatures, proof steps, local hypotheses, and goals reference one another, creating structural priors that can disambiguate similar text. Exploiting those priors could improve premise recall without changing the downstream prover.

## 5. Inputs and outputs

- **Input:** textual Lean representations of premises and tactic proof states, plus typed directed dependency edges available at the current source location.
- **Output:** a ranking of accessible premises; evaluation reports Recall@1, Recall@10, and mean reciprocal rank (MRR).
- **Not provided:** a proof term, tactic sequence, symbolic solver result, or theorem-level success flag. The model is a retriever that could feed ReProver or a hammer.

## 6. Formalization granularity

The unit is a tactic-mode proof state and its next-tactic premise labels, exactly the LeanDojo/ReProver retrieval task. Premise nodes represent declarations; state nodes represent intermediate goals with local hypotheses and goals. There is no long-horizon proof planning or repository-level refactoring.

## 7. Lean/Mathlib version

The graph is extracted from the LeanDojo Mathlib benchmark at commit `29dcec074de168ac2bf835a77ef68bbe069194c5`, chosen to match the official ReProver repository. The PDF does not state the exact Lean executable/toolchain or Mathlib release name beyond this commit, so a fresh extraction may still drift.

## 8. Dataset construction

LeanDojo extraction is extended to build a heterogeneous graph `G=(V,X,E)` with `V=P union S`, textual node features `X`, and relation-typed reference edges. Premise-premise edges come from names/signatures/proofs; state-premise edges come from local hypotheses, goals, and next-tactic dependencies. A separate import/file graph is retained for accessible-premise filtering. Appendix A reports 440,487 total nodes: 180,907 premise nodes and 259,580 state nodes. Edge totals are 1,769,158 premise-premise and 4,210,203 premise-state, with 379,861 next-tactic labels.

## 9. Train/dev/test split

The paper adopts the same random train/validation/test split as Yang et al. (2023) and evaluates on the LeanDojo test set. It does not report theorem counts for each split in the paper, and it does not evaluate the LeanDojo novel split, creation-time split, or cross-project transfer. The authors explicitly list those realistic splits as future work.

## 10. Contamination controls

Using the official LeanDojo commit and split supports direct comparison with ReProver. During evaluation, the import graph and source order restrict candidate premises to declarations available at that point, reducing future-premise leakage. However, the graph is trained transductively over the full premise graph (proof edges are excluded), and no pretraining/statement-contamination audit or time-split result is reported.

## 11. Method

Step 1 initializes premise and state features with ReProver's ByT5 dual encoder. Step 2 applies a two-layer relational graph convolutional network (RGCN) over typed directed edges, aggregating normalized neighbor messages into premise embeddings. Step 3 treats a query proof state as a temporary node connected to its referenced premises and performs one state-side message-passing step, with edge directions preventing information flow from a state to future/dependency nodes. Cosine similarity of the refined state and premise embeddings produces the ranking. Six independently trained models are averaged and optionally smoothed with exponential moving average (EMA).

![Dependency extraction example](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0027-textual-structural-premise/verified/graph-extraction-p002-verified-20260716.png)

## 12. Agent state, actions, observations and tools

- **State:** graph node features, typed incoming references, current proof-state text, accessible-premise mask, and model ensemble/EMA parameters.
- **Action:** score all accessible premise nodes and return top-ranked declarations.
- **Observation:** retrieval rank/recall; there is no compiler or proof-search feedback loop in the paper.
- **Tools:** LeanDojo extraction, ReProver ByT5 encoder, RGCN layers, InfoNCE training, Optuna, six-model ensemble, and EMA.

## 13. Retrieval component

The retriever is dense cosine search over graph-refined embeddings. Initial text representations are ReProver's ByT5-small features; the RGCN adds relation-specific messages from premise and context dependencies. The paper gives no FAISS/index implementation, top-k latency, memory footprint, or reranker. At evaluation, candidate availability is restricted by imports and source order, but the separate file/import graph is not used during training or model scoring.

## 14. Verifier/compiler feedback

There is no end-to-end verifier in P0027. Lean is used offline to extract references and states, and the source-order/import graph enforces what a premise selector could have seen. Retrieval predictions are scored against next-tactic labels; the paper does not run Aesop, ReProver generation, a hammer, or kernel compilation after retrieval.

## 15. Memory

The graph itself is persistent model context: 440k nodes and millions of typed edges are encoded during training. At query time a temporary state node aggregates referenced premise embeddings. No cross-task cache, online graph updates, or user-defined premise ingestion is described; newly added declarations would require extraction/index updates.

## 16. Search/planning

There is no learned search planner. Optuna tunes architecture and regularization on validation Recall@10; a fixed two-layer RGCN and six-model average are then evaluated. Retrieval is a single forward pass followed by ranking, with no adaptive k, solver-aware reranking, or retry policy.

## 17. Reward or selection signal

Training uses a multi-positive InfoNCE loss: for each state, all valid premises in `y_s` are positives and all other premises are negatives, with cosine similarity and temperature `tau=0.0138` in the final configuration. Proof-dependency edges are removed from the transductive training graph to avoid trivial label memorization. Model selection maximizes validation Recall@10; no proof-rate or runtime reward is used.

## 18. Baselines

The primary baseline is ReProver with a ByT5-small encoder, rerun on the same LeanDojo random split. The paper notes that its baseline numbers differ from Yang et al. (2023), likely because the ReProver implementation improved after publication. There are no symbolic MePo/random baselines, end-to-end prover baselines, or graph architectures beyond the two graph ablations.

## 19. Metrics

Retrieval metrics are Recall@1, Recall@10, and MRR on the LeanDojo test set. Relative improvements are reported against the reproduced ReProver baseline. Ablations remove context-to-premise or premise-to-premise graph relations; because ensembling is disabled for fair compute, their “no ablation” numbers differ from the headline ensemble result. No confidence intervals, per-domain breakdown, latency, proof success, or calibration metrics are reported.

## 20. Main quantitative results

ReProver baseline obtains R@1 `13.42%`, R@10 `39.60%`, MRR `0.3283`. The GNN retriever reaches `17.98%`, `50.04%`, `0.4095` (relative gains +33.98%, +26.36%, +24.73%). Adding EMA reaches `18.31%`, `50.33%`, `0.4140` (+36.44%, +27.10%, +26.10%). These are retrieval gains only; the paper does not show how many downstream proofs would compile.

![RGCN refinement and result-page audit](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0027-textual-structural-premise/verified/results-p004-verified-20260716.png)

## 21. Ablations

Without ensembling, “no ablation” scores `17.43/48.52/0.4010` (R@1/R@10/MRR), or `17.74/48.70/0.4048` with EMA. Removing the context graph yields `17.30/49.99/0.4008`, or `17.58/50.13/0.4057` with EMA. Removing the premise graph yields `17.45/49.30/0.4008`, or `18.18/49.98/0.4096` with EMA. Thus graph removal can improve R@10/MRR, especially with EMA. The authors conclude that InfoNCE, all-negative sampling, EMA, or other training choices may explain much of the headline gain; the graph contribution is not isolated.

## 22. Cost and compute

The final model uses two RGCN layers, hidden size 1024, ReLU, node dropout `0.256`, edge dropout `0.142`, residual connections, batch size 1024, gradient accumulation of two batches, 120 epochs, learning rate `0.00499`, weight decay `2.359e-5`, and InfoNCE temperature `0.0138`. Training used three NVIDIA A6000 48GB GPUs, two Intel Xeon Silver 4410Y CPUs, and 512GB RAM. Tuning took about one day plus 12 hours; the six-model final ensemble took about one day. Retrieval latency and peak inference memory are not reported.

## 23. Failure taxonomy

The paper does not report theorem-level failures because no proof search is run. The measurable failure mode is a missed next-tactic premise (R@10 only 50.33%), with likely causes including text ambiguity, incomplete graph context, inaccessible-premise masking, and graph oversmoothing/noise. The ablation reversal is a methodological failure mode: structural edges can add noise or expose the model to confounds rather than useful signal.

## 24. Semantic-faithfulness evaluation

No natural-language semantic task is evaluated. Labels are extracted from compiled Lean tactic proofs, so a retrieved premise is formally relevant to the recorded next tactic. There is no check that a downstream agent uses the premise in a semantically intended proof, and no robustness test under theorem statement changes.

## 25. Code/data availability

The modified extraction and learning pipeline is linked at `https://github.com/JobPetrovcic/GNNReProver/tree/lighweight` (repository spelling as printed in the PDF). ReProver is referenced through the LeanDojo project. The paper does not give a release commit, pretrained checkpoint URL, serialized graph, or exact preprocessing command beyond the Mathlib commit.

## 26. Reproduction difficulty

Medium. The model is modest and the training recipe/resources are specified, and the source commit is named. Reproduction still requires LeanDojo extraction at the exact commit, millions of typed edges, Optuna tuning, six runs, and matching ReProver implementation; the repository branch name and typo-like `lighweight` path should be verified before scripting.

## 27. Strongest contribution

It provides a clean graph/text retrieval interface for Lean: typed signature, goal, proof, and state edges can be propagated without allowing future premises to leak backward. The appendix graph statistics and explicit ablations make the method easy to plug into P05/P0001-style retriever comparisons.

## 28. Strongest limitation

The causal claim “structure helps” is underdetermined by the paper's own ablation table. The graph model also changes the loss, all-negative sampling, EMA, and ensemble recipe relative to the baseline, while no matched text-only InfoNCE control is reported. Random-split retrieval metrics do not establish novel-library or end-to-end proving gains.

## 29. Claims not supported by experiments

- “Outperforms ReProver” is true for the reported random-split retrieval metrics, not for theorem proof rate, latency, or novel/time splits.
- “Relational information is beneficial” is plausible but not isolated: graph ablations sometimes improve the metric.
- The graph's transductive training is not evidence of online generalization to newly defined premises.
- A +26% relative R@10 gain should not be compared directly with end-to-end hammer/prover percentages.
- No claim about compatibility with adaptive retrieval, external solvers, or version drift is tested.

## 30. Direct implication for my project

P05 should include P0027 as a graph-augmented retriever baseline, but pair it with a text-only model using the same InfoNCE, all-negative sampling, EMA, and ensemble budget. P0001/P0026 can supply end-to-end proof-rate tests to determine whether a 10-point R@10 gain survives symbolic proof search. P09 should treat source-order masking and graph extraction as a possible repository-coherence signal, not as proof of cross-file repair.

## 31. Possible reusable implementation

Reuse LeanDojo graph extraction, typed relation IDs, source-order/import accessibility masks, ByT5 initialization, two-layer RGCN message passing, multi-positive InfoNCE, EMA, and six-seed averaging. Add a strict text-only matched control, graph edge dropout sweeps, time/novel splits, online insertion tests, and downstream hammer/proof-rate logging.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | low | Retrieval only; no compiler-driven patch generation. |
| P02 Sketch2Lean-IR | low | No typed intermediate representation or proof planning. |
| P03 LeanSpec-Critic | low | No semantic critic or statement audit. |
| P04 ProvableForm | low | Does not rank or revise theorem statements for proofability. |
| P05 AdaRetrieve | **high** | Direct graph/text premise-routing baseline; must beat it under matched training controls. |
| P06 PatchMem | medium | Persistent graph context is related, but no patch memory/replay. |
| P07 DynAlignBench | medium | Static graph/text alignment, no dynamic benchmark labels. |
| P08 LemmaMiner | medium | Dependency edges expose reusable lemmas, but no failure-driven mining loop. |
| P09 RepoCoherence | medium-high | Typed cross-file dependency graph overlaps repository coherence, though no repair/evaluation. |
| P10 AgentEvalLean | medium | A retrieval component baseline, not an agent or verifier study. |

## 33. One experiment this paper makes necessary

Train four matched retrievers on the same frozen graph and split: ByT5 + original ReProver loss, ByT5 + InfoNCE/all negatives, text-only InfoNCE + EMA/ensemble, and full RGCN. Report R@1/R@10/MRR, edge-type ablations, calibration, latency, and end-to-end LeanHammer proof rate on random, novel, and time splits. This factorial identifies whether the gain comes from structure, objective, negative sampling, EMA, or ensembling.

## 34. Questions or contradictions requiring cross-paper checking

1. Does the RGCN gain persist under P0026's whole-proof premise labels rather than LeanDojo next-tactic labels?
2. Are graph edges complementary to P05 adaptive routing, or does routing already select the same dependency neighborhood?
3. How much does the source-order/import mask, rather than message passing, explain performance on random versus novel splits?
4. Can online graph updates handle local/user-defined premises without retraining or leaking future declarations?
5. When fed to LeanHammer or ReProver generation, does the higher R@10 improve proof rate, or does it increase irrelevant premise load and solver time?
