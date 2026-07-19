# Retrieval and Memory

## Retrieval is a family of actions

P0001 retrieves a local accessible premise for a proof state; P0025 retrieves global premise groups and alternative proof routes; P0037 retrieves concept dependencies and illustrative theorem usage; P0012 traverses typed formal/informal graphs; P0022 exposes LeanDex as one action in a coding agent; P0039 contrasts oracle-curated dependency context with full repository context. A single Recall@k number cannot compare these units.

## What the evidence supports

LeanDojo/ReProver improves proof success but loses sharply on novel premises. LeanSearch v2 transfers group-retrieval gains to a fixed proving loop. DRIFT's illustrative context is crucial on dependency-heavy benchmarks, while fixed context can hurt MiniF2F. TheoremGraph's graph expansion improves MathlibQR but transfers negatively to chained MathlibMPR. VeriSoftBench shows an oracle dependency closure beats noisy full context, while the learned retrieval problem is left open. These results support adaptive routing, not another static top-k encoder (E021-E026, E035).

## Memory is not one thing

P0017 retains within-task self-managed context; P0016 retains iteration history; P0038 stores Whiteboard/Repository items; P0018 stores blueprints, Git/PR/issues and compaction state; M2F stores provenance and project artifacts. None is a clean cross-task verified patch replay experiment. Generic “memory improves agents” is therefore not novel. A defensible P06 factor is a patch record with precondition, postcondition, source/version hash, proof of replay and negative-transfer status.

P0014 makes the memory collision sharper: its 9,237 strategy bank stores version compatibility and compilation-cost metadata, then filters/reranks the same bank for length, speed and target toolchain. The paper's cosine-only compile-time failure and missing bank artifact leave a reproducibility gap, but not a conceptual novelty gap. P0026/P0027 further require symbolic and graph/text retrieval controls before an adaptive policy can claim an effect.

## Adaptive routing state

The router should observe goal shape, declaration kind, dependency depth, current compiler error, candidate accessibility, version match, retrieval margin/diversity, recent yield, memory hit quality, remaining token/compiler budget and semantic risk. Actions should include no retrieval, local premise, global group, graph expansion, patch replay, illustration context and abstain. The policy must be allowed to stop or return empty.

## Required baselines

At minimum: no retrieval, fixed local top-k, LeanDojo-style local retrieval, LeanSearch-v2 global groups, graph expansion, BM25/dense, and a cheap deterministic tactic/`exact?` baseline. For memory: no memory, free-text transcript, verified patch replay and version-mismatched replay. Use the same prover and paired task list; report candidate recall, proof/semantic success, calls, tokens, latency, cost and routing regret relative to an oracle.

## Decision

P05 remains a conditional pilot and possible second project. Its novelty is a verifier-aware, cost-aware routing policy across retrieval granularities, with abstention and version awareness. P06 is reserve and should not start until the retrieval pilot shows that memory, rather than better context selection, is the bottleneck.
