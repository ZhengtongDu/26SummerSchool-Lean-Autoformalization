# P0016 Reproduction audit

## Paper-reported contract

- Freeze one SorryDB task to repository URL, branch, commit, file coordinates, Lean version, and extracted goal.
- Replace exactly one target `sorry`; require the modified file to compile, the `sorry` count to decrease by one, and all remaining goals to be unchanged (Appendix F).
- Main split: 1,000 recent tasks selected cyclically across repositories from SorryDB-2601 (Appendix G).
- One-shot models use `pass@1`/`pass@32`; self-correcting and agentic methods use at most 16 iterations. The Gemini agent may use LeanSearch for up to five tool rounds per iteration.

## Repository verification

- **Source:** <https://github.com/SorryDB/SorryDB>
- **Access date:** 2026-07-16
- **Observed HEAD:** `83bd1976b2c0891dfd6dc997cd61956df7005a7f`
- **License:** Apache-2.0
- **Released:** snapshot JSON, 1,000-task split, indexing code, local/cloud runners, tactic/LLM/agent strategy templates, verification logic, tests, and evaluation commands.
- **Exact paper revision:** unknown. HEAD postdates arXiv v2 and cannot be assumed identical to the experiment code.

The repository README confirms the frozen data paths, but its headline table disagrees with the PDF for Kimina and calls the snapshot "2601 sorries" despite the paper's 5,663 count. Reproduction must use the frozen JSON and paper tables rather than README prose.

## Missing settings

- Exact paper code commit and raw per-task trajectories.
- API model snapshots, temperatures/top-p, retry policy, and provider-side changes.
- LeanSearch index revision, query logs, and tool-result cache.
- Random seeds and independent repetitions.
- Wall-clock/concurrency/backend details and compiler timeouts for all strategies.
- Kernel-checker version and a complete bypass test suite.

## Minimal faithful rerun

1. Pin repository HEAD only for tooling, then separately pin the released SorryDB-2601 split and verify every task checksum.
2. Materialize each historical repository/toolchain in an isolated cache and run the baseline verifier before inference.
3. Select one documented model snapshot; freeze prompts, temperature, token limit, search index, compiler timeout, and stop policy.
4. Save every prompt, candidate, search call/result, compiler observation, proof state, verifier decision, token count, and stop reason as JSONL.
5. Recompute `pass@1`, `pass@k`, category macro-average, union coverage, and cost with paired confidence intervals.
6. Add a kernel-level final check and adversarial tests for `sorryAx`, added axioms, target modification, and remaining-hole mutation.

## Reproduction risk

**High:** the data and verifier are unusually well released, but the historical multi-repository environments and proprietary inference/search stack prevent exact numerical replay without additional artifacts.

