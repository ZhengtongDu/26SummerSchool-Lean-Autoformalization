# Reading Batches

The 21 must-read papers are grouped by direct competition and dependency. Each batch has 5-8 papers.

## Batch 1: Evaluation, Minimal Agents, and Real-World Contracts

- P0017 A Minimal Agent for Automated Theorem Proving
- P0016 SorryDB
- P0015 MathlibPR
- P0039 VeriSoftBench
- P0036 The Signal-Coverage Matrix
- P0011 Surface Sensitivity

Immediate synthesis: `Context/research/syntheses/batch_01_evaluation.md`.

## Batch 2: Retrieval Substrates and Routing

- P0001 LeanDojo
- P0025 LeanSearch v2
- P0037 DRIFT
- P0012 TheoremGraph
- P0022 Numina-Lean-Agent

Immediate synthesis: `Context/research/syntheses/batch_02_retrieval_routing.md`.

After Batch 2: update evidence registry, claim map, novelty collisions, and project scores.

## Batch 3: Compiler Feedback, Repair, and Decomposition

- P0009 Process-Driven Autoformalization
- P0031 APRIL / Learning to Repair Lean Proofs from Compiler Feedback
- P0032 APOLLO
- P0019 Mechanic
- P0038 OpenProver

Immediate synthesis: `Context/research/syntheses/batch_03_feedback_repair.md`.

## Batch 4: Faithfulness and Project-Scale Formalization

- P0010 FormalAlign
- P0035 The Faithfulness Gap
- P0028 Lean-GAP
- P0033 M2F
- P0018 LeanMarathon

Immediate synthesis: `Context/research/syntheses/batch_04_semantics_and_long_horizon.md`.

After Batch 4: update evidence registry, claim map, novelty collisions, and project scores.

## Second-Tier Triage

- P0013 Formal Conjectures
- P0030 Beyond the Library
- P0014 Lean Refactor
- P0026 Premise Selection for a Lean Hammer
- P0027 Combining Textual and Structural Information for Premise Selection in Lean
- P0029 Construction-Verification / AMBER

Upgrade only when the paper changes novelty, supplies a critical benchmark/baseline, directly overlaps the top five, contradicts a must-read, reports a negative result, or is a necessary predecessor.

## Concurrent upgrade

P0041 FormalRx was added after the batch plan because it changes the standalone semantic-critic decision. It is fully read in `Context/research/literature/paper-capsules/P0041/` and compared in `Context/research/syntheses/concurrent_work.md` and `autoformalization.md`.
