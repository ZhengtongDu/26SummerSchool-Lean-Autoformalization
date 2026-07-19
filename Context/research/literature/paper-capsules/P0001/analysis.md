# P0001 - LeanDojo: Theorem Proving with Retrieval-Augmented Language Models

> Evidence basis: arXiv:2306.15626v2 PDF, downloaded and visually audited on 2026-07-16. PDF SHA-256: `8eb0b3e351150d330202e30af528c9eb548a79905f52bdb0db04686a75b02649`. Claims below are separated from repository/reproduction observations in `reproduction.md`.

## Personal assessment

LeanDojo is the foundational retrieval baseline for this batch. Its strongest scientific contribution is not merely ReProver's score, but the exposed compiler/elaborator provenance contract: accessible premises, resolved fully qualified names, tactic states, and a reliable interactive environment. The main caution is that the headline benchmark is theorem-level and the paper openly notes possible GPT-4 contamination; the novel-premises split is much more informative than the random split.

## 1. Citation and version

Kaiyu Yang, Aidan M. Swope, Alex Gu, Rahul Chalamala, Peiyang Song, Shixing Yu, Saad Godil, Ryan Prenger, and Anima Anandkumar. *LeanDojo: Theorem Proving with Retrieval-Augmented Language Models*. arXiv:2306.15626v2 [cs.LG], 27 October 2023; PDF footer identifies the 37th NeurIPS 2023 Track on Datasets and Benchmarks.

## 2. Publication status

The inspected PDF identifies a NeurIPS 2023 conference paper (Datasets and Benchmarks track). It is not only an arXiv draft.

## 3. Problem definition

The paper addresses two linked problems: extracting proof-state/premise data from Lean source and using that data to generate verified tactics. ReProver receives a current tactic state, retrieves a small ranked set of library premises, concatenates state and premises, and generates the next tactic; a search procedure composes tactics into a proof (Sections 3-5).

## 4. Why the problem matters

Raw Lean files omit intermediate states, resolved premise identities, and runtime feedback that a learning prover needs. A math library contains far more possible constants than fit in a model context, so premise selection is a central bottleneck. Reproducible open tooling also matters because prior systems relied on private data and large compute (Introduction, pp.1-3).

## 5. Inputs and outputs

- **LeanDojo extraction:** repository files and a Lean elaborator produce file DAG/ASTs, tactic states before/after actions, and premise definitions/usages with fully qualified names.
- **ReProver:** input is a proof state plus retrieved premise text; output is a tactic string. The interactive API exposes `initialize(theorem)` and `run_tac(state, tactic)` and returns a next state or error.
- **Benchmark:** JSON records contain theorem metadata, traced tactics, states, and premise provenance.

## 6. Formalization granularity

The primary task is theorem-level tactic proof generation over Lean 3 mathlib; a Lean 4 port is reported in Appendix D. The unit of retrieval is a premise used by one tactic state, not a complete global proof plan. The dataset also contains definitions as premises, not only theorem statements.

## 7. Lean/Mathlib version

The main benchmark uses Lean 3 mathlib commit `19c869efa56bbb8b500f2724c0b77261edbfa28`, released 2023-10-11 (p.6). Appendix D uses mathlib4 commit `3ce43c18f614b76e161f911b75a3e1ef641620ff`, released 2023-10-21 (p.28). The extraction-time modified Lean is used only for provenance, not evaluation.

## 8. Dataset construction

LeanDojo Benchmark is extracted from mathlib across 3,384 files: 98,734 theorems/proofs, 130,262 premise definitions, 217,776 tactics, and 129,243 tactics with at least one premise; the average is 2.13 premises among those tactics (Section 4). The Lean 3 split has 94,734 train, 2,000 validation, and 2,000 test theorems. A separate `novel_premises` split forces each test proof to use at least one premise never used in training, grouping similar theorem blocks to prevent memorization (Fig.3, pp.6-7).

## 9. Train/dev/test split

Two independent splits are reported: `random` and `novel_premises`, both with 94,734/2,000/2,000 train/validation/test theorem counts. MiniF2F and ProofNet are test-only transfer sets without training theorems. Lean 4 Benchmark 4 has 102,514 theorem/proof records with 2,000 validation and 2,000 test (Appendix D).

## 10. Contamination controls

The `novel_premises` construction controls premise overlap with training, but it does not establish model pretraining cleanliness. The authors explicitly warn that many mathlib proofs were public before GPT-4's September 2021 cutoff, so the GPT-4 baseline may be contaminated (Appendix C.2). No source-level deduplication audit against ByT5 pretraining is reported.

## 11. Method

The retriever is a DPR-style Transformer encoder with average pooling and cosine similarity. It is trained with a mean-squared contrastive objective over positive and in-batch negative state-premise pairs. Two domain-specific choices matter: restrict candidates to premises accessible through imports/earlier declarations, and sample hard in-file negatives alongside random negatives. The tactic generator is `google/byt5-small` (299M parameters), conditioned on the state and up to 100 retrieved premises; best-first search ranks generated tactics by accumulated log likelihood (Sections 5 and Appendix C.1).

## 12. Agent state, actions, observations and tools

LeanDojo is an interactive environment rather than a language-model agent. State is a serialized proof goal/local context; the action is a tactic; observation is the next state, completion, or error. The environment provides initialization and tactic execution, and can be used for training, evaluation, or RL. It supports tactic-style proofs; term proofs can be wrapped as `exact X` (Section 4).

## 13. Retrieval component

Retrieval is the core ReProver contribution. Candidate premises are restricted from 130,262 total to an average 33,160 accessible premises. The encoder precomputes premise vectors and retrieves by cosine similarity without a separate reranker. During proving, 100 premises are retrieved for each state and the concatenated input is truncated to the generator limit.

## 14. Verifier/compiler feedback

Lean execution supplies authoritative state transitions and errors. The paper reports that an earlier interaction tool misjudged 21.1% of ground-truth proofs, while LeanDojo's environment reduces this to 1.4% (Section 4; Appendix A.2). Feedback is used by search, but ReProver is trained on human-written tactics rather than online compiler trajectories.

## 15. Memory

No persistent cross-theorem memory is used. Premise embeddings are an offline index and proof search maintains only the current tree/frontier; there is no episodic trajectory store or patch memory.

## 16. Search/planning

At each proof state the generator emits 64 beam-search tactic candidates; a best-first search expands states by cumulative tactic log likelihood. This is local tactic search, not an explicit global sketch, planner, or adaptive routing policy.

## 17. Reward or selection signal

Retriever training uses the cosine-similarity regression objective in Equation (1); tactic generation uses cross-entropy on human tactics. At inference, best-first search selects states by summed log likelihood, and a single run is accepted if Lean finds a complete proof within ten minutes. No RL reward or learned stopping policy is used.

## 18. Baselines

Premise retrieval compares BM25, retrieval over all premises, and a no-in-file-negative ablation. Proof generation compares `tidy`, GPT-4 zero-shot tactic generation (35 proposed tactics/state), and a no-retrieval ReProver ablation. The paper declines direct same-condition comparison with other private LLM provers. MiniF2F and ProofNet are transfer evaluations, not matched baselines.

## 19. Metrics

Premise selection uses R@1/R@10 and MRR. Theorem proving uses Pass@1 under one attempt and a ten-minute wall-clock limit. Transfer results use Pass@1 on MiniF2F and ProofNet. Interaction reliability is measured by the fraction of ground-truth proofs misjudged as incorrect.

## 20. Main quantitative results

Table 1 (Lean 3): on `random`, ReProver reaches R@1 13.5, R@10 38.4, MRR 0.31; on `novel_premises`, 9.1/27.6/0.24. BM25 gives 6.7/17.2/0.15 and 5.9/15.5/0.14. Table 2 reports Pass@1 (%): `random` tidy 23.8, GPT-4 29.0, ReProver 51.2, no retrieval 47.6; `novel_premises` 5.3, 7.4, 26.3, and 23.2 respectively. Transfer Pass@1 is 26.5% on MiniF2F and 13.8% on ProofNet; the authors found 33 and 39 proofs without existing Lean proofs, respectively, with caveats in Appendix C.4.

![LeanDojo results](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0001-leandojo/verified/results-p009-verified-20260716.png)

## 21. Ablations

Restricting retrieval to accessible premises and adding in-file negatives both improve Table 1 over their ablations. Removing retrieval drops proof Pass@1 by 3.6 points on random and 3.1 points on novel premises. The large random-to-novel gap (51.2% to 26.3%) shows that retrieval does not remove distribution-shift difficulty. Lean 4 Appendix D reports ReProver 48.6%/19.9% versus no retrieval 44.5%/16.2% on random/novel splits.

## 22. Cost and compute

ReProver training is reported as five days on one NVIDIA A100 80GB (about 120 GPU hours); evaluation is two days on eight V100 GPUs. ByT5-small has 299M parameters. Retriever/generator training uses AdamW, batch size 8, 2,000-step linear warmup then cosine decay, learning rates `1e-4` and `5e-4`, three negatives/example with one in-file negative, 0.5 retrieved-premise dropout, and a 2,300-token generator input limit. Search emits 64 beam candidates/state. GPT-4 uses a 1,024-token output limit and requests 35 tactics/state. No energy, API cost, or random-seed report is provided.

## 23. Failure taxonomy

The paper does not present a formal error taxonomy. It identifies premise inaccessibility, hard same-file negatives, memorization through near-duplicate theorem blocks, distribution shift on novel premises, tactic timeouts/inapplicability, and proof-environment misjudgment. The absence of semantic-faithfulness labels leaves statement drift outside the evaluation.

## 24. Semantic-faithfulness evaluation

None. A successful proof is checked against a fixed formal theorem; the benchmark does not test whether a natural-language intent is faithfully represented. The 33/39 newly found proofs are useful library-completion leads but are not human semantic audits.

## 25. Code/data availability

The paper releases LeanDojo extraction/interaction code at `https://github.com/lean-dojo/LeanDojo`, documentation at `https://leandojo.readthedocs.io`, and benchmark/model artifacts (Lean 4 benchmark DOI `10.5281/zenodo.8040109`; main benchmark licensing metadata says CC BY 2.0 and component licenses). Exact experiment checkout and current compatibility are audited separately in `reproduction.md`.

## 26. Reproduction difficulty

Medium. The data schema, model checkpoint, hyperparameters, and mathlib commits are unusually explicit for this literature, but reproducing the original Lean 3 environment requires historical toolchains and substantial GPU time. GPT-4 contamination, private baseline implementations, and the distinction between Lean 3 and Lean 4 add comparison risk.

## 27. Strongest contribution

The strongest contribution is a reproducible provenance substrate: elaborator-level premise resolution plus a reliable interactive Lean API, then a benchmark that explicitly tests unseen-premise generalization. ReProver demonstrates that a small generic model can benefit from this substrate.

## 28. Strongest limitation

The headline random-split gains overstate generalization relative to the novel-premises split, and neither split measures semantic faithfulness or repository-level maintenance. Retrieval is step-local and fixed-budget rather than a global proof-strategy router.

## 29. Claims not supported by experiments

- “First” retrieval-augmented LLM prover is a historical priority claim, not established by exhaustive comparison.
- Open release does not by itself prove current toolchain reproducibility or parity with private systems.
- Newly discovered MiniF2F/ProofNet proofs are not validated as mathematically intended statements beyond formal checking.
- The 1.4% interaction error rate is measured on the authors' test protocol, not all Lean projects or versions.

## 30. Direct implication for my project

P05 should treat accessible-premise masking, fully qualified provenance, and fixed-prover downstream evaluation as mandatory controls. A new router must beat ReProver under the same candidate budget or reduce retrieval/compile cost; simply replacing the encoder is insufficient. P10 can reuse LeanDojo's state/action contract for a minimal-agent baseline.

## 31. Possible reusable implementation

Reuse the `initialize`/`run_tac` trace schema, accessible-premise computation, in-file negative construction, `novel_premises` split, and best-first proof harness. Add error-state/query logging, version manifests, semantic audit labels, and per-task cost counters before extending it with adaptive routing.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | low | No local patch repair objective. |
| P02 Sketch2Lean-IR | low | Fixed formal targets; no statement IR. |
| P03 LeanSpec-Critic | low | No semantic NL/formal alignment evaluator. |
| P04 ProvableForm | medium | Supplies proofability/retrieval baseline but not candidate-statement selection. |
| P05 AdaRetrieve | high | Direct premise-retrieval predecessor; novelty must be adaptive routing or cost-aware control. |
| P06 PatchMem | low | No persistent repair memory. |
| P07 DynAlignBench | medium | Strong theorem/proof dataset, but no dynamic semantic labels. |
| P08 LemmaMiner | medium | Premise provenance can support missing-lemma mining. |
| P09 RepoCoherence | medium | File/import DAG substrate, but theorem-level only. |
| P10 AgentEvalLean | medium | Interactive API and search baseline; no agent component science. |

## 33. One experiment this paper makes necessary

Run a paired comparison on the `novel_premises` split with ReProver, a no-retrieval generator, and an adaptive router under equal generator tokens, maximum Lean calls, and wall-clock budget. Log accessible-candidate recall, query count, duplicate queries, first compiler error, proof success, and semantic audit of any natural-language statement. Report whether routing improves success or only shifts cost.

## 34. Questions or contradictions requiring cross-paper checking

1. Does LeanSearch v2's global premise retrieval outperform step-level ReProver when both feed the same fixed prover loop?
2. How much of the `novel_premises` gap is caused by unseen declarations versus proof-state/model capacity?
3. Can TheoremGraph or DRIFT's informal/formal bridge improve candidate queries without violating accessible-premise constraints?
4. Does LeanDojo's 1.4% interaction error rate hold on current Lean 4 and repository-scale projects?
5. Can a semantic-faithfulness gate distinguish the 33/39 newly discovered proofs that compile but may not match intended statements?

