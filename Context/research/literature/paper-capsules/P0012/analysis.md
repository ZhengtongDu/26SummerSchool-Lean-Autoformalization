# P0012 - TheoremGraph: Bridging Formal and Informal Mathematics

> Evidence basis: arXiv:2606.25363v1 PDF, downloaded and visually audited on 2026-07-16. PDF SHA-256: `c3053f07fc0fd2d8137648f0a65fbe02fb3a59e3a1e6e39077893b53e5abc07d`.

## Personal assessment

TheoremGraph is primarily a retrieval substrate and data-model contribution, not a single new prover. Its value is the explicit separation of informal edge provenance, typed Lean dependency edges, and a slogan-based cross-formality bridge. The paper is unusually useful for routing research because it also reports a negative transfer result: QR-tuned concept-retrieval interventions lower chained-premise recall. That boundary argues for task-specific routers rather than one universal graph signal.

## 1. Citation and version

Simon Kurgan, Evan Wang, Eric Leonen, Sophie Szeto, Luke Alexander, Artemii Remizov, Jarod Alper, Giovanni Inchiostro, and Vasily Ilin. *TheoremGraph: Bridging Formal and Informal Mathematics*. arXiv:2606.25363v1 [cs.IR], 24 June 2026.

## 2. Publication status

The inspected PDF is an arXiv v1 preprint. No peer-reviewed venue is claimed in the document.

## 3. Problem definition

Construct a statement-level dependency graph spanning informal mathematics (LaTeX/arXiv theorem-like statements) and formal Lean declarations, then make the two graphs searchable in one semantic space. The graph must preserve edge provenance/types and support cross-formality matching, theorem retrieval, autoformalization context, premise selection, and citation recovery.

## 4. Why the problem matters

Informal papers cite at paper level and omit many obvious proof dependencies; formal libraries expose dense declaration-level dependencies but cover only a fraction of mathematical literature. A unified graph can improve provenance, duplicate-result discovery, retrieval, autoformalization, and agent navigation while exposing uncertainty instead of pretending informal edges are complete.

## 5. Inputs and outputs

- **Informal extractor:** mathematics-tagged arXiv LaTeX/source -> statement nodes, proofs, metadata, and candidate directed edges.
- **LeanGraph:** Lean 4 environments/projects -> human-facing declaration nodes and typed dependency edges (`extends`, `field`, `sig`, `proof`, `def`, `docref`).
- **Bridge:** statement/declaration -> one-line slogan -> 4096-dimensional embedding; formal-to-informal rank-1 candidate plus GPT-5.4 `exact`/`inexact`/`wrong` label.
- **Downstream tools:** ranked declarations, graph expansion, autoformalization context, premise-selection candidates, or citation predictions.

## 6. Formalization granularity

Nodes are individual theorem-like statements, definitions, propositions, and Lean declarations. Edges are dependency/provenance relations, not proof terms for a target theorem. Downstream autoformalization generates statement skeletons ending in `:= sorry`; no complete theorem proving benchmark is the core task.

## 7. Lean/Mathlib version

LeanGraph spans Mathlib v4.27-v4.29 and 25 Lean projects. The paper reports 351,397 Mathlib declarations across those versions and 388,105 declarations/11,335,708 total edges across all projects. Exact project commits and a single reproducible toolchain are not listed in the PDF.

## 8. Dataset construction

The informal graph parses 11.7M theorem-like environments and recovers 18.32M deduplicated candidate edges: deterministic 5.23M, heuristic 6.47M, notation 7.88M. The formal graph is extracted from elaborated Lean environments. Cross-formality validation uses 1,595 blueprint informal-formal pairs (1,308 informal statements, 1,577 formal declarations). Matching sweeps 385,657 filtered formal declarations against the informal corpus; 100,799 candidates at cosine >=0.8 receive valid GPT-5.4 labels.

## 9. Train/dev/test split

This is an infrastructure/evaluation paper rather than a supervised end-to-end model. Extractor validation samples 500 papers. Blueprint retrieval uses 1,530 evaluable queries from 1,577 pairs. Statement-only autoformalization evaluates 24 Mathlib v4.30 theorems while retrieving over v4.29. MathlibQR uses the fair-810 subset (171 declarations). Premise-policy experiments use validation n=150 and report training-size probes of 1,000 and 5,060 targets; exact train/test manifests are not supplied.

## 10. Contamination controls

Version separation (v4.30 targets versus v4.29 retrieval) reduces memorization in the 24-target experiment. Blueprint and citation-recovery samples are held out by construction, and the paper discusses licenses. No comprehensive LLM pretraining contamination audit is reported; closed model knowledge and arXiv overlap remain possible.

## 11. Method

Informal extraction combines deterministic reference/citation parsing, backward-looking heuristic/proximity edges, and Qwen3-235B notation definition/use detection. LeanGraph runs at elaborator Environment level and filters kernel-generated artifacts while retaining human-facing declarations. Slogans are generated through an escalating prompt chain; Qwen3-Embedding-8B (4096 dimensions, normalized) indexes both corpora. A pgvector HNSW/binary-quantized shortlist supports rank-1 matching, then GPT-5.4 judges candidates with names, signatures, slogans, titles, and LaTeX context. Downstream interventions add name/signature passages, name matching, query rewriting, wider shortlist, and one-hop graph expansion.

## 12. Agent state, actions, observations and tools

TheoremGraph itself is not an agent. API/MCP users can query nodes, edges, and neighborhoods, but the paper does not define a persistent policy or action loop for the main graph. A separate premise-selection appendix frames a bounded query policy as an MDP over a TheoremSearch API (at most six queries, top-k=10), but this is an auxiliary experiment.

## 13. Retrieval component

Shared slogan embeddings provide cross-modal dense retrieval. Formal declarations are filtered to remove constructors and compiler-internal names; at `ann_k=50`, 55.3% obtain an informal candidate. Blueprint partner Hit@1/Hit@10 is 43.5%/69.9%; high-similarity non-partner candidates are often valid alternatives. For MathlibQR, the slogan-only baseline reaches Recall@10 0.586; adding name/signature/search/graph raises it to 0.775 (Config E) without an LM reranker, within 0.5pp of LeanSearch v2 reranked 0.780.

## 14. Verifier/compiler feedback

The graph extraction uses Lean's elaborated, type-checked environment, which is a strong provenance signal. The cross-formality judge is an LLM, not a kernel proof. Statement-only autoformalization permits at most three typecheck calls, but no iterative repair policy. BEq/semantic proof feedback is not used by the main graph bridge.

## 15. Memory

The graph and embeddings are persistent external memory: nodes, typed edges, slogans, source metadata, and judged matches can be queried later. The paper does not study replayable proof patches, episode-level memory policies, or memory staleness under library updates.

## 16. Search/planning

Core matching is one rank-1 nearest-neighbor query plus optional one-hop graph expansion. The auxiliary premise policy emits up to six natural-language queries and can condition on prior retrieval results, but greedy evaluation finds only modest gains; graph expansion supplies much of the recall improvement. There is no learned stopping rule tied to Lean compiler feedback.

## 17. Reward or selection signal

Embedding cosine selects candidates; GPT-5.4 labels exact/inexact as matches and wrong as non-match. MathlibQR uses nDCG/Recall. Auxiliary SDPO trains a Qwen3-8B query policy with dependency recall reward; cross-paper graph expansion adds parent candidates. No reward is used to train the core graph extractor or slogan bridge.

## 18. Baselines

Extractor analysis compares deterministic, heuristic, notation, and union (`Any`) edge sets against an independent Kimi K2.5 judge. Bridge analysis compares GPT-5.4 (strict) with DeepSeek-V4-Pro (lenient) and blueprint partners. Autoformalization compares None/RAG/Library/RAG+Library. MathlibQR compares TheoremGraph configurations with LeanSearch v2 retriever and reranker. Auxiliary premise/citation studies compare Qwen base/SDPO, Gemini/GPT-5.5, dense retrieval, graph retrieval, and web search.

## 19. Metrics

Informal extraction uses judge-verified precision/rejection and F1. Cross-formality uses candidate coverage, Hit@1/10, cosine-bin match rate, label agreement, and Cohen's kappa. Autoformalization uses typecheck, strict proposition match, judged evaluated correctness, output tokens, and tool calls. MathlibQR uses Recall@10 and nDCG@1/5/10. Auxiliary studies use dependency recall, candidate count, exact/paper-level citation match, and graph-distance cosine similarity.

## 20. Main quantitative results

Table 2: deterministic edges are judge-verified 98.8% (4,989/5,051), heuristic 76.6% (3,535/4,616), notation 42.7% (2,665/6,241), and union 68.1% (9,855/14,481), with F1 0.642. GPT-5.4 affirms 47,952/100,612 decisive candidates (47.7%) above cosine 0.8; the >=0.9 tier has 6,353 matches (~87%). Blueprint Hit@1/10 is 43.5%/69.9%. Table 5 RAG raises evaluated autoformalization correctness from 5/24 (None) to 8/24 with 14k tokens/68 calls; RAG+Library is also 8/24. MathlibQR Config E gets Recall@10 0.775 and nDCG@10 0.548; LSv2 reranked is 0.780/0.623. QR-tuned interventions transfer negatively to chained MathlibMPR: group Recall@10 falls 0.224 -> 0.165.

![TheoremGraph matching pipeline](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0012-theoremgraph/figures/figure-1-p006.png)

![MathlibQR retrieval table and ablation](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0012-theoremgraph/verified/retrieval-p010-verified-20260716.png)

## 21. Ablations

Representation/search interventions are complementary but task-specific. Config A slogan-only is 0.586 Recall@10/0.380 nDCG@10; Config D name/signature/search is 0.767/0.550; Config E adds graph expansion for 0.775/0.548; Config F ranking-optimized reaches 0.733/0.558. Per-kind gains concentrate on structures, classes, definitions, and inductives; theorem/instance can decline slightly. GPT-5.4 versus DeepSeek labels differ in strictness, and expert calibration agrees with GPT-5.4 on 9/10 collapsed labels in the appendix.

## 22. Cost and compute

The paper does not report total GPU/CPU hours, API dollars, embedding throughput, or retrieval latency for the full graph. It reports Qwen3-Embedding-8B vectors in 4096 dimensions, HNSW/binary-quantized retrieval, and auxiliary SDPO settings (LoRA rank 16, four rollouts, EMA 0.01, hybrid lambda 0.5) but not a complete resource ledger. GPT-5.4/DeepSeek/Gemini/web calls are hosted-model evaluations.

## 23. Failure taxonomy

Rejected deterministic edges include explicit author-declared restatements that the judge deems non-dependencies; heuristic failures often connect adjacent sibling theorems; notation failures connect shared symbols with unrelated concepts. Judge-only edges reveal implicit proof dependencies omitted from prose. Cross-modal failures include high-cosine but wrong statements (`Ne.symm` versus equality symmetry), inexact generalizations/special cases, and missing counterparts at ann_k=50.

## 24. Semantic-faithfulness evaluation

The exact/inexact/wrong judge is a semantic audit of candidate links, but it is not a formal equivalence proof. GPT-5.4 sees richer context than slogans alone (name, signature, title, LaTeX) and agrees with a second pass at 93.2% match/non-match (kappa 0.86) on 500 candidates; expert calibration is only ten examples. The paper correctly keeps inexact links as retrieval matches while warning that they cannot be treated as proof identity.

## 25. Code/data availability

The paper provides TheoremGraph data, informal/Lean extractors, HTTP API, and MCP interface through theoremsearch.com and releases judged matches via `https://huggingface.co/datasets/uw-math-ai/theoremmatching`. Because arXiv default licenses do not grant redistribution, the public judged subset is 23,399 candidates gated for non-commercial research; slogans/judgments/metadata are CC-BY-NC-SA-4.0 and source licenses govern statement reuse. Exact release commit is not named.

## 26. Reproduction difficulty

High. The schema and many counts are clear, but reproducing 11.7M arXiv parsing, closed-model slogan/judge calls, 25 Lean projects, license-filtered release, and evolving Mathlib snapshots is expensive. Downstream 24-target and premise-policy experiments also depend on hosted APIs and undisclosed prompts/logs.

## 27. Strongest contribution

A typed, provenance-aware bridge between informal and formal mathematics at statement scale. The graph is useful even when individual edges are noisy because extractor labels and formal edge types let downstream systems choose precision/coverage tradeoffs.

## 28. Strongest limitation

The bridge is candidate infrastructure, not a trusted mathematical equivalence graph. Informal dependencies are incomplete/noisy, slogans are lossy, and LLM judgments collapse exact and inexact matches for recall. The negative MathlibMPR transfer shows that one representation does not solve all retrieval regimes.

## 29. Claims not supported by experiments

- A judged cross-formality match is not a machine-checked equivalence or proof dependency.
- Public release does not imply full reproducibility because licensing, closed models, and exact graph snapshots are constrained.
- MathlibQR gains do not establish better global premise retrieval or agent-level proof success; the paper reports a negative transfer instead.
- Citation recovery graph gains are confounded by an uncontrolled web-search baseline and unequal navigation budgets.

## 30. Direct implication for my project

P05 can use typed graph expansion as a router feature, but must separate concept retrieval (name/signature/slogan) from chained premise retrieval. P08 can mine repeated dependency neighborhoods, while P03/P04 should treat exact/inexact labels as candidate evidence rather than semantic certificates. Versioned graph snapshots and edge provenance belong in every evaluation record.

## 31. Possible reusable implementation

Reuse LeanGraph edge taxonomy, slogan rescue chain, shared normalized embedding index, blueprint Hit@k check, one-hop parent expansion, and extractor-label filtering. Add budget-aware graph expansion, proof-state/error conditioning, exact/inexact sublabels, and a kernel/BEq audit before promoting links to proof memory.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | low | No repair loop. |
| P02 Sketch2Lean-IR | medium | Shared formal/informal representation is adjacent, but no typed intermediate repair. |
| P03 LeanSpec-Critic | medium | Semantic judge and slogan matching overlap, but no learned faithfulness critic. |
| P04 ProvableForm | medium | Cross-formality candidate links aid statement selection; no proofability gate. |
| P05 AdaRetrieve | **high** | Graph expansion and adaptive premise-policy experiments are direct retrieval comparators. |
| P06 PatchMem | medium | Persistent graph memory is related but not verified patch memory. |
| P07 DynAlignBench | medium | Large semantic matching audit, but no dynamic benchmark contract. |
| P08 LemmaMiner | **high** | Typed dependency graph is a strong substrate for lemma mining. |
| P09 RepoCoherence | medium | Project-scale Lean dependency extraction, not coherence evaluation. |
| P10 AgentEvalLean | medium | API/MCP substrate supports agents, but no component causal study. |

## 33. One experiment this paper makes necessary

Build a versioned graph router with three actions—slogan/name search, one-hop typed expansion, and no expansion—and learn a stopping policy from proof-state/compiler outcomes. Compare against dense-only and fixed expansion at matched candidate count, retrieval calls, and tokens on MathlibQR plus MathlibMPR. Measure group recall, downstream proof success, exact/inexact/wrong link rate, and graph staleness after a Mathlib update.

## 34. Questions or contradictions requiring cross-paper checking

1. Can deterministic LeanGraph edges improve LeanSearch v2's global premise groups without adding false parent candidates?
2. How should inexact (generalization/special case/one-way iff) links be represented for proof agents?
3. Does DRIFT's illustrative theorem selection benefit from TheoremGraph cross-paper twins or only local Lean dependencies?
4. What fraction of GPT-5.4-affirmed matches survives expert review with full source-paper proofs and Lean kernel checks?
5. Does graph expansion remain useful under a fixed candidate/token budget rather than the paper's recall-oriented widening?

