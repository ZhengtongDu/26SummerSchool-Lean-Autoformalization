# P02: Verifier-Aware Retrieval/Repair Pilot

This pilot uses a 100-task stratified slice of the released SorryDB-2601 split. It compares cheap automation, no-retrieval iterative repair, fixed local retrieval and an adaptive router. Per-task Lean and dependency revisions remain separate strata; a pooled number without version-stratified analysis is invalid.

Every candidate, retrieval result, compiler observation and stopping decision must be written to JSONL. The adaptive policy is not allowed hidden retries or a larger token/compiler budget.
