# Library Evolution and Repository Coherence

## What is already covered

P0015 MathlibPR evaluates build-passing snapshots for merge readiness using eight review axes and within-PR pairs. P0016 SorryDB captures real holes across 78 repositories and multiple Lean versions. P0039 VeriSoftBench measures theorem proving with project-local definitions across 23 repositories. P0033 M2F builds a large provenance-linked project and repairs fixed signatures. P0018 LeanMarathon evolves research-paper projects through blueprint/DAG, Git/PR memory and CI. Together these works cover much of the original P09 “keep a project coherent” pitch (E009-E012, E032-E035).

## Remaining scientific gaps

The open gap is not another project-scale agent. It is a measurable library-evolution event: a refactor, import/API change, merge conflict, or version shift with a semantic and build contract. Required outcomes include regression count, duplicate declarations, import churn, API compatibility, source-faithfulness and reviewer effort. MathlibPR's historical labels mix technical defects with abandonment/timing; LeanMarathon's unit-distance example shows build/CI is insufficient; M2F's external baselines are not matched.

P0013 and P0030 are metadata-only leads for discovery/library extension. They should not move P08 into the top five until a full read establishes a stable dataset and a reusable-lemma endpoint. P09 is stopped in its broad form. A narrower future project could measure version-aware refactoring or merge-safe verified patches, but it is outside the current three pilots.

## Reusable artifacts

Use MathlibPR's snapshot/diff-base/pair manifest and eight-axis schema; SorryDB's one-hole verifier and repository pins; VeriSoftBench's dependency-depth metadata and proof-body elision; M2F's provenance spans and accept/revert objective; LeanMarathon's blueprint/PR state log. Keep source licenses and repository revisions separate from paper claims.

## Decision

Library evolution is a benchmark slice for P07/P10, not an independent main project. Any future P09 proposal must beat a local non-agent refactor checker and report semantic preservation across at least two Lean/Mathlib revisions.
