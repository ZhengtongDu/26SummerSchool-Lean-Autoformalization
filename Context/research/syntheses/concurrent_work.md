# Concurrent Work Audit (2026-01-16 to 2026-07-16)

This is a six-month novelty search, not an unbounded literature survey. Discovery sources were the Deep Research pack, arXiv API records queried on 2026-07-16, OpenReview/PMLR links, and existing `../ReadPaper` skill notes. A local note is treated as discovery evidence unless the primary PDF/repository is separately marked verified.

## Highest-impact additions missing or underweighted in Deep Research

| Work | Date/status | Primary locator | Verification level | Candidate impact | Action |
|---|---|---|---|---|---|
| **FormalRx: Rectify and eXamine Semantic Failures in Autoformalization** | 2026-07-06; ICML 2026 accepted | arXiv:2607.04655v1 | **Full `read-paper` + PDF/repo/data audit** as P0041 | Fatal P03/P07 broad framing; high P01/P04/P10 | Required baseline; P03 stop |
| **OpenProver** | 2026-07-10; CICM 2026 | arXiv:2607.09217v1 | Must-read P0038 in progress | P10 role topology/whiteboard/repository collision | Full queue read |
| **What Helps Agentic Lean Provers? A Trace-Level Attribution Study** | ICML 2026 AI for Math workshop | OpenReview `ShhLinF41r` | Existing `read-paper` note from primary PDF; API currently challenge-blocked | Directly occupies P10's trace-level attribution framing | Treat as closest work; reproduce only replicated compiler-feedback result |
| **Faults in Our Formal Benchmarking** | ICML 2026 | OpenReview `bHYAWawd4A` | Existing `read-paper` note; public `atp-checkers` reported | Raises P07 bar: 10,318 items/13 variants, static guards + semantic audit | Required benchmark-audit baseline |
| **APE-Bench: Evaluating Automated Proof Engineering for Formal Math Libraries** | arXiv:2504.19110v3, 2026-02-02 update | arXiv:2504.19110; GitHub `xinhjBrant/APE-Bench` | Existing full `read-paper` note; primary PDF/repo known | Direct P07/P09/P10 repository/versioned task contract | Add to verified benchmark matrix |
| **Editable Proof Sketch for Automated Theorem Proving** | ICML 2026 | OpenReview `mI3K0e1KsN` | Existing `read-paper` note from primary PDF | Major P02 collision: editable sketch/hole workflow | P02 survives only as Lean representation/TSyntax causal study |
| **Compile to Compress** | arXiv:2604.18587v2; ICML 2026 | arXiv:2604.18587 | arXiv metadata verified; existing full note | Direct local verifier-conditioned tree repair, P01/P10 | Required P01 baseline; supports no-go generic repair |
| **DAPS: Dependency-Aware Premise Selection** | ICML 2026 workshop | OpenReview `9Ll1y5OFn9` | Existing `read-paper` note; anonymous repo reported | Key structured retrieval baseline for P05/P08 | Required retrieval baseline if P05 proceeds |
| **Retriever Portfolios** | arXiv:2605.31176v1; ICML 2026 | arXiv:2605.31176; code `mstou/retriever-portfolios` | arXiv metadata verified; existing full note | Generic portfolio/routing prior for P05 | Cite as non-Lean routing predecessor |
| **Lean Refactor** | arXiv:2605.20244v1 | arXiv:2605.20244 | **Full `read-paper` + PDF/asset audit as P0014**; central bank artifact still not released | Version-filtered strategy retrieval directly threatens P05/P06/P09 | Treat as required conceptual baseline; direct reproduction remains high risk |
| **Formal Conjectures** | arXiv:2605.13171v1 | arXiv:2605.13171 | arXiv metadata verified; second-tier P0013 | Evolving 2,615-item benchmark and library-growth prior for P08 | Metadata triage sufficient unless P08 enters top five |
| **MathlibLemma** | ICML 2026 | GitHub `Sequential-Intelligence-Lab/MathlibLemma` | Existing full `read-paper` note | 4,028 folklore-lemma benchmark; P08 closest work | Required if P08 revived |
| **Enhancing Neural Theorem Proving via High-Quality Data Selection and Verifier Feedback** | ICML 2026 | OpenReview `B61SpkriNe` | Existing full `read-paper` note/repo reported | Verifier-feedback/data-selection baseline, mostly Isabelle | Secondary P01/P10 comparator |

## Validation corrections to Deep Research

1. The starter pack is **40 papers**, not the proposed 120-160 full library; the queue contains 21 must-read and 6 second-tier items. The report correctly calls it a starter later, but executive wording can be misread as a completed broad review.
2. The report's low collision score for P07 and P10 is outdated. FormalRx, Faults in Benchmarking, APE-Bench, and the trace-attribution study substantially raise both novelty bars.
3. P01's closest work list omitted M2F VeriRefine and Compile to Compress, both of which already implement local verifier-conditioned refinement.
4. P02's closest-work list underweights Editable Proof Sketch and LeanMarathon's executable blueprint.
5. P06's generic memory claim underweights LeanMarathon external memory and Lean Refactor's version-aware strategy retrieval.
6. “DRIFTBench released” is not verified: the audited BPF page had no working code/data download and its Table 1 count conflicts with prose.
7. FormalAlign's “code available” claim is not supported by the audited repository revision; it contains data/perturbation utilities but not the core training/evaluation implementation.

## Recent-work decision effects

- **Stop:** P03 and broad P09.
- **Reframe/no generic claim:** P01, P02, P06, P07, P10.
- **Still unresolved pending experiments:** P05 adaptive Lean retrieval and P04 proofability-aware faithful selection; P0014's promised bank/checkpoint release is also unresolved.
- **Reserve only:** P08 until MathlibLemma/Formal Conjectures/Beyond the Library are compared.

## Search stopping status

The six-month concurrent-work condition is satisfied at the discovery/triage level. The global literature stop condition is **not yet met**: top-five closest-work counts and the “10 consecutive additions do not change taxonomy/ranking/design” criterion must be recomputed after all must-reads and upgraded P0014/P0026/P0027 decisions. Until then, only novelty-relevant additions are admitted; broad search expansion is paused.
