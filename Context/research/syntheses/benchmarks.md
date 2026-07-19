# Benchmark and Evaluation Contracts

## Existing benchmark strata

| Stratum | Evidence | Strength | Missing field |
|---|---|---|---|
| paired paraphrase | P0011 | deterministic stress rules and error taxonomy | exact release, held-out split, semantic gold |
| statement semantic cells | P0036, P0041 | separates type, semantic, diagnosis and correction | judge calibration, source-group split, released traces |
| reviewed statement corpus | P0028 | 430 two-person-reviewed Lean-GAP items with exact environment | train/dev/test and contamination audit |
| real proof holes | P0016 | pinned repositories and exact one-hole verifier | hidden test, matched budgets, model cutoff audit |
| repository theorem proof | P0039 | 23 repositories, curated/full context and dependency metadata | controlled learned retrieval and cost ledger |
| library merge readiness | P0015 | 15,895 snapshots, within-PR pairs, staged review schema | technical/social label separation and full-benchmark agent runs |
| semantic drift/probes | P0035 | controlled/wild faithfulness framing | public DRIFTBench release, count reconciliation, oracle coverage |

## Unified item schema

Every benchmark item used by a pilot should have: `item_id`, source URL and license, source commit/hash, generator or perturbation recipe, seed group, Lean image, Mathlib commit, imports, canonical NL statement, formal target, proof/proof-hole coordinates, split, contamination notes, semantic labels, reviewer provenance, expected artifact and failure taxonomy. Agent runs add model endpoint, prompt hash, temperature, token/compiler/tool/wall-clock budgets and trajectory JSONL.

## Metrics

Report a vector, not one score: parser/elaboration pass, TS/SO/TO/BF, proof success, repository/project build, merge/readiness or source faithfulness, paired confidence intervals, cost, latency, tokens, compiler calls, retrieval calls, invalid calls, duplicate queries, loops and stopping failures. For class-imbalanced review tasks include AUROC, balanced accuracy, per-class recall and abstention utility. For retrieval include candidate recall/precision and downstream proof success.

## Split and contamination rules

Freeze source-group and time splits before model calls. Never place paraphrases, mutations, or descendants of one seed across train and test. Hash goals and repository files against training/index snapshots where possible. Treat oracle-curated context as a separate upper-bound condition, not a normal baseline. If a semantic judge is used, calibrate on a disjoint set and reserve an expert-audited test slice.

## Benchmark decision

P07 remains valuable only as a contract/artifact release that combines these strata. A benchmark made only of synthetic corruptions, typechecking outcomes or LLM labels would collide with existing work. The first release should be small, content-addressed and reproducible; scale can follow after the protocol is stable.
