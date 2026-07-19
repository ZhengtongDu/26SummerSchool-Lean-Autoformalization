# P0026 - Premise Selection for a Lean Hammer

> Evidence basis: arXiv:2506.07477v2 PDF, downloaded and visually audited on 2026-07-16. PDF SHA-256: `7fab87e7f3d9c6a5152176fe7163c6d5fe78a898a51b4eccbddd6f9f12f949f0`. Quantitative claims below are tied to the inspected ICLR 2026 version.

## Personal assessment

This paper closes an important systems gap between premise retrieval and an actually callable Lean tactic. LeanPremise is trained for the end-to-end objective of closing a goal, then feeds both Aesop and a translated external prover; the resulting LeanHammer is materially stronger than the retriever-only framing. The evidence is unusually useful for P05 because it exposes retrieval, translation, search, and proof reconstruction ceilings separately. It is still a small random holdout (500 test theorems), one Lean release, and a heavily Mathlib-shaped distribution, so the 21% claim should not be read as broad theorem-proving coverage.

## 1. Citation and version

Thomas Zhu, Joshua Clune, Jeremy Avigad, Albert Q. Jiang, and Sean Welleck. *Premise Selection for a Lean Hammer*. arXiv:2506.07477v2 [cs.LG], 25 February 2026; published as an ICLR 2026 conference paper. The inspected file is v2.

## 2. Publication status

The PDF header identifies ICLR 2026. It also carries an arXiv v2 identifier and date; repository/API state is not frozen by the paper, so the conference label should not be used to infer a specific code release.

## 3. Problem definition

Build a domain-general hammer for Lean: select a manageable set of relevant definitions and theorems, translate the dependent-type-theory goal to higher-order logic, invoke an external automated theorem prover, and reconstruct a kernel-checkable Lean proof. The premise selector must work for theorem completion, not merely predict the next tactic, and must accept premises defined locally by a user.

## 4. Why the problem matters

Lean libraries contain hundreds of thousands of possible premises. Missing one relevant lemma blocks otherwise routine automation, while a selector that cannot be called from Lean or cannot see newly defined local facts is impractical. A hammer also needs recall-oriented retrieval, a symbolic proof search stage, and proof reconstruction; improving only one component can leave the overall tactic unchanged.

## 5. Inputs and outputs

- **Input:** a Lean proof state, accessible imported/earlier premises, local hypotheses, and (at runtime) newly defined signatures.
- **Retrieval output:** ranked premises, normally `k1=16` for Lean-auto and `k2=32` for direct Aesop premise rules.
- **Terminal output:** a Lean term/tactic proof accepted by the kernel, or a failure/timeout diagnostic. Intermediate outputs include translated TH0/HOL problems, Zipperposition proof traces, and the premise subset passed to Duper.

## 6. Formalization granularity

The target is theorem- and subgoal-level proof completion. Training states include the beginning and intermediate states of tactic proofs, while the label is the set of premises used across the entire theorem proof. The hammer is intended for small gaps and short proofs, not full long-horizon theorem synthesis.

## 7. Lean/Mathlib version

All extraction and experiments use Lean v4.16.0. Premises come from Mathlib, Batteries, and Lean core; the paper does not give an exact Mathlib commit or lockfile. This matters when comparing the retrained ReProver baseline and when replaying accessible-premise filtering.

## 8. Dataset construction

The authors extract 469,965 proof states from 206,005 Mathlib theorem proofs and 265,348 filtered premises from Mathlib, Batteries, and Lean core. Each state has 12.45 relevant premises on average, yielding 5,817,740 state-premise pairs. Signatures include docstrings (when present), theorem/definition kind, fully qualified name, arguments, and normalized type with notation disabled. A blacklist removes 479 basic logic theorems and Lean-language/metaprogramming declarations.

## 9. Train/dev/test split

The main Mathlib evaluation randomly holds out 500 theorems for validation and 500 for test. The paper also evaluates the non-Mathlib splits of `miniCTX-v2-test` (Carleson, ConNF, FLT, Foundation, HepLean, Seymour), using a selector trained on Mathlib. No time-based or novel-premise split is reported for the primary experiment.

## 10. Contamination controls

The random holdout separates the reported Mathlib test theorems from selector training, but the paper does not provide a statement-hash audit against pretraining corpora. The random-forest baseline is explicitly trained on all Mathlib data, including evaluation theorems, and has retrieval errors; its numbers are therefore an upper bound, not a clean comparison. The out-of-Mathlib miniCTX test is the strongest generalization check.

## 11. Method

LeanPremise uses an encoder-only transformer and cosine retrieval over accessible premises. Its hammer-aware extractor gathers term-style and tactic-style proofs, all intermediate states, implicit premises created by automation, and explicit `rw`/`simp`/`simpa` dependencies. The full LeanHammer pipeline calls Aesop first; selected premises become Aesop application rules and are also passed to Lean-auto. Lean-auto translates the goal plus premises to higher-order logic, Zipperposition searches, and Duper reconstructs the proof from only the premises used by the external proof. Cheaper `aesop`, `auto`, and `aesop+auto` variants are exposed, and `cumul` tries all four.

![LeanHammer pipeline](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0026-lean-hammer/verified/pipeline-p004-verified-20260716.png)

## 12. Agent state, actions, observations and tools

- **State:** normalized proof state, accessible premise pool, retrieval cache, Aesop subgoals, translated TH0 problem, external proof result, and reconstruction diagnostics.
- **Actions:** encode/retrieve premises, add Aesop rules, invoke Lean-auto/Zipperposition, call Duper, or try a cheaper pipeline variant.
- **Observations:** Lean goal changes, compiler/translation errors, Zipperposition success/failure, Duper reconstruction status, and timeout/heartbeat status.
- **Tools:** LeanPremise server, FAISS, Aesop, Lean-auto, Zipperposition, Duper, and a Lean tactic API.

## 13. Retrieval component

For state `s` and accessible pool `P_s`, the selector returns `top-k` by cosine similarity of normalized state and premise embeddings. It does not train a separate reranker because recall is more valuable than precision for a hammer and `k>=16` reduced reranking gains. The server caches embeddings for fixed Mathlib versions and computes only new user-premise signatures at runtime; typical pools are about 70k premises and selection takes about one second amortized on CPU (under one second on a single GPU).

## 14. Verifier/compiler feedback

Lean is the final authority. Aesop can normalize and apply retrieved premises; Lean-auto either rejects unsupported dependent-type features or emits a translated problem; Zipperposition supplies a candidate proof; Duper reconstructs a proof-producing Lean term. Experiments enforce a 10-second Zipperposition limit, 300-second per-theorem wall-clock limit, and Lean's 200,000-heartbeat default. A proof found externally but not reconstructed is counted as failure.

## 15. Memory

The persistent memory is the premise embedding cache: fixed-version Mathlib signatures remain cached, while new local signatures are uploaded and cached on demand. There is no trajectory memory, theorem-level replay buffer, or cross-session learning in the user-facing tactic. Training uses negative premise sampling and a masked loss, but this is model memory rather than agent memory.

## 16. Search/planning

The search controller is a fixed symbolic composition rather than a learned planner. Aesop receives high-priority direct premise applications (20%); Lean-auto receives the first 16 premises at 10% priority. `cumul` runs all variants because a partial pipeline can prove goals that `full` does not. The number of premises is tuned on Mathlib-valid by a sweep; the chosen `k1=16`, `k2=32` are not adapted per theorem.

## 17. Reward or selection signal

LeanPremise is trained with a masked InfoNCE contrastive objective at temperature `tau=0.05`; each batch has `B=256` positive state-premise pairs and `B-=3` sampled negatives per state. Positives shared by another state are masked out of that state's denominator. At inference there is no reward model: a candidate is accepted only when Lean compilation/reconstruction succeeds within the resource limits.

## 18. Baselines

The quantitative comparison includes no selector, a random forest selector from Piotrowski et al. (reported as an upper bound), MePo, and a retrained 218M-parameter ReProver. Ground-truth premises provide a theoretical upper bound. Neural model sizes are LeanPremise-small (23M), medium (33M), and large (82M). The paper also reports unions with MePo and cumulative results across model sizes.

## 19. Metrics

Retrieval is measured by recall@16 and recall@32 over the paper's whole-proof ground-truth premise set. End-to-end performance is theorem proof rate for `aesop`, `auto`, `aesop+auto`, `full`, and `cumul`. Runtime is mean seconds on Mathlib-test for pipeline variants. Out-of-domain results are proof rates on six miniCTX-v2 splits. No confidence intervals or repeated random seeds are reported.

## 20. Main quantitative results

On Mathlib-test, LeanPremise-large reaches recall@16 `63.5%` and recall@32 `72.7%`; LeanHammer-full proves `30.1%` and cumul `33.3%`. Accumulating model sizes raises full/cumul to `34.5%/37.3%`, and accumulating with MePo to `38.2%/39.6%`, against ground-truth `41.0%/43.0%`. ReProver gives `12.0%/22.3%` full/cumul under this whole-proof label definition. Mean runtime is 0.92s (aesop), 4.3s (auto), 4.9s (aesop+auto), and 6.6s (full). On miniCTX-v2, large-selector full averages `20.7%` versus `14.9%` with no premises and `26.1%` with ground truth; relative to the ground-truth ceiling, the paper reports 73.5% on Mathlib and 79.4% on miniCTX.

![LeanHammer proof-rate and runtime analysis](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0026-lean-hammer/verified/rates-p018-verified-20260716.png)

## 21. Ablations

On Mathlib-valid with the medium selector, the full/cumul rates are `34.6%/37.6%`. Naive pretty-printing/no blacklist/no `simp`/`rw` extraction lowers recall to `57.5/66.8` and full/cumul to `33.1%/35.2%`; removing sampled negatives lowers recall to `51.8/59.5` and full/cumul to `33.0%/36.8%`; removing the positive-loss mask lowers recall to `59.1/69.6` and full/cumul to `34.4%/38.4%` (the cumul increase is attributed to noise). Pipeline variants show each component contributes, but cheaper variants sometimes solve different theorems.

## 22. Cost and compute

Large-selector training costs 6.5 A6000-days. Evaluation runs up to 16 parallel theorem tests on 16 CPUs and 512GB RAM, allocating one CPU/32GB per theorem (actual memory usually under 4GB). The external prover is capped at 10 seconds per call and 300 seconds per theorem. The paper reports no API cost because all components are local/open-source, but does not report total training energy or wall-clock for extraction.

## 23. Failure taxonomy

Appendix D.5 attributes auto-setting failures with ground-truth premises to: 21.7% translation failures (26.7% with learned premises), 43.6% translated-but-unproved by Zipperposition (50.4% learned), 1.6% Zipperposition proofs not reconstructable by Duper (1.2% learned), 0.0%/0.4% other errors, and 33.1%/21.3% successful. The remaining failures mix missing retrieval, unsupported dependent-type translation, and reasoning outside Aesop/Zipperposition/Duper (notably induction and arithmetic). Most solved theorems have 1-2 human proof lines and at most eight filtered premises; long proofs are outside the hammer's practical envelope.

## 24. Semantic-faithfulness evaluation

There is no natural-language statement-to-proof faithfulness task. Every theorem statement is already formal, and success means the reconstructed term type-checks. This is appropriate for a hammer but leaves open whether an upstream agent changed a theorem statement or selected an unintended formal target.

## 25. Code/data availability

The paper links data extraction at `https://github.com/cmu-l3/ntp-toolkit/tree/hammer`, training at `https://github.com/hanwenzhu/LeanHammer-training`, the server at `https://github.com/hanwenzhu/lean-premise-server`, the API at `https://github.com/hanwenzhu/premise-selection`, and tactics at `https://github.com/JOSHCLUNE/LeanHammer`. It states that extracted data, trained models, and baselines are released, but gives no commit or environment lock in the PDF.

## 26. Reproduction difficulty

Medium-high. The pipeline and repositories are public, and the experiment contract is detailed enough for a faithful rerun. Exact Mathlib snapshot, model checkpoints, random seeds, extraction artifacts, solver versions, and hardware scheduling are not frozen; rebuilding the 6.5 A6000-day large model and matching external-prover behavior is costly.

## 27. Strongest contribution

The paper makes premise selection an end-to-end, kernel-checked Lean capability: hammer-aware labels, normalized signatures, dynamic local-premise ingestion, a unified Aesop/Lean-auto/Zipperposition/Duper pipeline, and explicit cost-quality variants. The whole-proof label definition is a meaningful correction to next-tactic retrieval when the goal must actually close.

## 28. Strongest limitation

The 33.3%/37.3% proof rates remain far below the 43.0% ground-truth ceiling, and the ceiling itself is limited by translation/search/reconstruction. A random Mathlib split and one Lean release do not establish robustness to novel projects, temporal library drift, or research-scale proofs. Retrieval and symbolic components are also not evaluated under equal end-to-end budgets across all baselines.

## 29. Claims not supported by experiments

- “First domain-general hammer in Lean” is a systems-scope claim; the paper does not compare every contemporaneous internal tactic combination.
- “21% more goals” depends on the selected baseline/setting and the paper's whole-proof ground-truth definition; it is not a universal theorem-proving improvement.
- “Robust out-of-Mathlib generalization” is supported by six miniCTX splits but not by time-split or large research repositories.
- User accessibility is demonstrated by an API and latency estimate, not by a user study or installation-success rate.
- The 21% gap to prior selectors mixes data extraction, loss, signature formatting, and hammer pipeline differences; no fully matched factorial isolates each cause.

## 30. Direct implication for my project

P05 should treat LeanHammer as the strongest symbolic end-to-end baseline: evaluate retrieval recall and proof completion separately, include a ground-truth-premise ceiling, and report translation/reconstruction errors rather than only final success. P06 can test whether cached local premises and whole-proof labels improve patch replay. P10 should expose hammer variants as tools with explicit latency/heartbeat budgets instead of treating retrieval as a standalone oracle.

## 31. Possible reusable implementation

Reuse normalized fully qualified signatures, accessible-premise filtering, dynamic local-premise upload, FAISS caching, masked multi-positive InfoNCE, whole-proof plus implicit-premise extraction, and a cascading `aesop -> Lean-auto -> external prover -> Duper` verifier. Instrument every stage with retrieved IDs, translation status, solver result, reconstruction status, heartbeats, and theorem-level stop reason.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | medium | LeanHammer already closes compiler-visible gaps, but does not learn patch edits or repair trajectories. |
| P02 Sketch2Lean-IR | low | No typed intermediate proof sketch; retrieval labels are premise sets. |
| P03 LeanSpec-Critic | low | Kernel checking is present, but no independent semantic critic. |
| P04 ProvableForm | low-medium | Dynamic premises aid proofability, but there is no statement-ranking benchmark. |
| P05 AdaRetrieve | **high** | Learned premise retrieval, accessible filtering, and cost-aware k selection are direct baselines. |
| P06 PatchMem | medium-high | Local-premise cache is related, but no verified patch memory/replay evaluation. |
| P07 DynAlignBench | medium | Pipeline variants expose cost/quality trade-offs, not dynamic alignment labels. |
| P08 LemmaMiner | medium | Whole-proof/implicit premise extraction mines useful lemmas, but no repeated-failure mining loop. |
| P09 RepoCoherence | medium | Accessible dependency scope is modeled, but not repository-level coherence or cross-file repair. |
| P10 AgentEvalLean | medium-high | A strong callable symbolic tool and baseline for any agent evaluation. |

## 33. One experiment this paper makes necessary

Run a matched factorial on a frozen Mathlib time/novel split: selector (LeanPremise, ReProver, MePo), label definition (next-tactic vs whole-proof), pipeline component (Aesop, Lean-auto, Zipperposition, Duper), and premise budget. Keep Lean/Mathlib, solver, CPU, timeout, and random seeds fixed; report recall@k, proof rate, latency, heartbeats, translation failures, solver failures, and reconstruction failures. Add miniCTX and at least one research repository to test whether the hammer ceiling transfers.

## 34. Questions or contradictions requiring cross-paper checking

1. Does LeanPremise's whole-proof retrieval advantage persist on LeanDojo novel/time splits and TheoremGraph's graph-augmented representation?
2. Can P05's adaptive routing choose `aesop`/`auto`/`cumul` from goal diagnostics and reduce the 43% ground-truth ceiling gap?
3. How much of the ReProver gap is due to normalized signatures and implicit-premise labels versus InfoNCE and negative sampling?
4. Can Lean-auto plus Duper handle the dependent-type and arithmetic failures that dominate Appendix D.5, or should a complementary `grind`/arithmetic backend be learned?
5. Does local-premise caching remain fast and sound when a large research repository changes definitions across files and toolchain versions?
