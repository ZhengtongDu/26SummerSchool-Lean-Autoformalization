# P0039 Reproduction audit

## Paper-reported contract

- Use 500 hole-free, nontrivial theorems from 23 pinned repositories; preserve source APIs and project structure.
- Curated context includes proof-used repository items and transitive definitions with proof bodies elided; full context includes all definitions/lemma statements, truncated to model limits.
- General models: `pass@8`, up to three compiler-feedback repairs, 300-second compilation timeout per candidate, original repository toolchain.
- Specialized systems: evaluate end to end without an extra external repair loop.

## Repository verification

- **Source:** <https://github.com/utopia-group/VeriSoftBench>
- **Access date:** 2026-07-16
- **Observed HEAD:** `0c3d7931433bfa5dfa5c04259e6660cf62f178c8`
- **License:** MIT for evaluation code; bundled/source repositories retain original licenses.
- **Observed contents:** `data/verisoftbench.jsonl`, `repos.json`, exact per-repository build configs, Dockerfile, extraction/evaluation code, prompt templates, analysis code, requirements, and ground-truth verifier.
- **Paper revision:** unknown. The audited HEAD was last pushed 8 May 2026 and postdates arXiv v1.

## Missing settings

- Exact API model snapshots, temperature/top-p, prompt sample examples, random seeds, and provider retry policy.
- Raw per-task generations/repairs, token usage, tool latency, and price.
- Exact truncation order and model-specific context caps for every full-context run.
- Full 500-task Goedel full-context evaluation; paper reports only 44 tasks.
- Aristotle implementation and the exact manual refactors for its 100-task subset.

## Minimal faithful rerun

1. Pin repository HEAD and verify the 23 source repository commit/license map in `repos.json`.
2. Build the Docker or local environments; run ground-truth verification and checksum all 500 tasks.
3. Freeze one open or API model, context cap, prompt, decoding, `k=8`, `r=3`, and 300-second compiler timeout.
4. Persist context IDs/order/truncation, every candidate, invented lemma, compiler message, repair, token count, and stop reason.
5. Recompute curated/full success and dependency-depth correlations; separately measure retrieved dependency recall for any non-oracle context method.
6. Avoid comparing against Aristotle unless the same task subset, helper exposure, environment, and budget are used.

## Reproduction risk

**High:** infrastructure is available, but historical multi-repository builds and proprietary/closed systems make exact reported numbers expensive and partially unreproducible.

