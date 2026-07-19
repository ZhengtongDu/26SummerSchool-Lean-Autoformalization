# Autoformalization and Semantic Alignment

## Scope and evidence boundary

This synthesis uses full PDF reads for P0009, P0010, P0011, P0028, P0035, P0036, P0037 and P0041. P0029, P0013 and P0030 remain metadata-only; their performance claims are deliberately excluded. Repository, dataset and supplement checks are kept separate in each paper directory.

## Problem definitions are different

The papers split into four contracts:

| Contract | Papers | Output | What is actually measured |
|---|---|---|---|
| NL to compilable signature | P0009, P0011, P0028 | Lean declaration, often with `sorry` | elaboration/type validity |
| NL/formal pair scoring | P0010, P0035, P0041 | score, verdict, probes or correction | evidence for source faithfulness |
| retrieval-assisted formalization | P0037, P0012 | statement plus retrieved premises/examples | semantic and type outcomes after context selection |
| project-scale formalization | P0033, P0018 | files, declarations, proof holes and provenance | project compilation, proof closure and human source checks |

These are nested only operationally. A `sorry`-bearing signature can be type-correct without being faithful, and a zero-`sorry` project can still formalize the wrong mathematical object. LeanMarathon's unit-distance failure (P0018, Section 4.9) is the clearest counterexample to treating kernel acceptance as semantic evidence (E001, E012).

## Data and contamination comparison

P0009 uses FormL4/MMA-like generated and filtered data and includes a small human evaluation. P0011 uses 60 deterministic paraphrase rules over ProofNet#/miniF2F, but no held-out theorem split or source-level deduplication. P0028's 430 reviewed statements are the strongest available semantic gold subset, yet the 1,966 exercise corpus is not a train/dev/test split and the Codex reference receives a different iterative budget. P0041 has 17,825 aligned seeds and a large taxonomy-guided candidate pool, but its random item-level 8:1:1 split does not group descendants of the same seed; this is a serious leakage risk. P0035 reports controlled and wild pairs but its downloadable manifest was not available at audit time, and the displayed Table 1 count conflicts with prose (E005). P0036 reuses benchmark families and discovers two gold statement bugs, while P0010 uses synthetic perturbations without a source deduplication audit (E003).

The practical rule is: a benchmark must freeze source hash, generator/perturbation recipe, seed group, Lean image, Mathlib commit, calibration split and item-level labels before a model score can be treated as evidence of generalization. None of the current papers satisfies all fields.

## Method and signal comparison

P0009's process-driven filtering uses compiler outcomes to select training pairs; P0010 combines CE and contrastive hidden-state alignment (Equations 1-5) and then thresholds an averaged certainty/similarity score. P0035 replaces a single learned score with bidirectional provability fingerprints, counterfactual probes, APBA and FGD. P0041 adds a 28-category SCI taxonomy, localization, correction and structured feedback. P0037 decomposes a statement into concept queries and retrieves illustrative theorems; P0012 uses typed graph edges and informal/formal bridges. P0036's SAF is a deterministic typed JSON IR plus a fixed translator, making it a useful representation probe rather than a complete agent.

The strongest mechanistic finding is not a headline F1. P0036 shows that Lean-Retry, Sample-Filter and SAF recover 23/61 type-only failures, but also create new semantic-only failures; Opus and GTED disagree by 26-37 points on feedback outputs. P0011 finds that when both paraphrase outputs compile, BEq+ equivalence is often high, so a large apparent robustness gap can be an API/code-generation gap. P0037 shows retrieval helps dependency-heavy ConNF and ProofNet but can hurt low-dependency MiniF2F. P0041's structured feedback raises a 100-problem accumulated Pass@8 pilot from 42% to 49% after two rounds, but the evaluation is not a proof of source faithfulness.

## Contradictory evidence

1. High FormalAlign precision on synthetic perturbations coexists with low recall on natural/human subsets and a missing core implementation release.
2. BPF's strong controlled F1 is weakened by incomplete oracle coverage, an unavailable DRIFTBench release, and the Table 1 count mismatch.
3. Lean-GAP's Codex reaches 95.5% elaboration on the source corpus, yet only 51.2% is judged faithful under its separate semantic table; the judge is not an expert certificate.
4. FormalRx improves diagnosis and feedback, but its random seed split may leak near-identical descendants.
5. M2F and LeanMarathon close thousands of proof holes/targets, but both rely on human source audits and strict environments; proof closure alone does not settle statement meaning.

## Consequence for projects

P03 cannot be a standalone binary critic: FormalAlign, BPF, Signal-Coverage and FormalRx cover learned, probe, cell-based and diagnostic variants (E019, E037). A viable P04 must use faithfulness as a gate and optimize downstream prover success, not just a judge score. P02 can survive as a controlled representation study if it reports TS/SO/TO/BF and proves that typed sketches reduce API failures without increasing semantic turnover. P07 must publish natural/source-group splits, expert labels, judge calibration and exact artifacts. P10 should log semantic state transitions on every agent trajectory.

## Required experiment

The minimum shared experiment is a source-hashed paired set with canonical statement, controlled paraphrase or naturally corrupted statement, candidate Lean signature, compiler result, semantic label, proofability result and expert audit. Compare raw text, typed sketch, retrieval-assisted generation, compiler retry and structured FormalRx/BPF-style feedback under identical token/compiler budgets. Report pass rate, TS/SO/TO/BF transitions, judge disagreement, cost and failure taxonomy; never collapse all outcomes into elaboration accuracy.
