# P0041 Reproduction Audit

## Frozen sources

- Paper: arXiv:2607.04655v1, downloaded/read/visually inspected with `read-paper` on 2026-07-16.
- Project page: `https://lark-ai-lab.github.io/formalrx/`.
- Dataset API revision: `4b7c6b883e0859e9bd38620a539bdcef408f91b4`.
- Public models discovered: `LARK-Lab/FormalRx-1.7B`, `FormalRx-4b`, and `FormalRx-8b`.

## Available

The public, ungated Apache-2.0 dataset repository contains `FormalRx_Test.jsonl`; API metadata reports 7,030 items and ~3.1 MB storage. Model repositories exist. Project page exposes paper, dataset, challenge, and results.

## Missing or ambiguous

- Source code for synthesis, training, evaluation, and self-refinement.
- Exact Mathlib commit, prompts, API model revisions, decoding settings, random seed.
- Source-group split manifest proving that variants of one seed do not cross train/test.
- Confirmed public availability of all diagnosis labels at the audited revision.

## Minimum faithful replay

1. Freeze seed IDs and split by seed before generating variants.
2. Pin Lean 4.24.0 plus exact Mathlib revision and use both REPL/Kimina paths as documented.
3. Recreate the 17,825 seeds, 70,832 injections, 56,673 compiled cases, and 52,521 re-tagged negatives with content hashes.
4. Train Qwen3-8B under Table 6 and release every prompt/seed/checkpoint selector.
5. Evaluate exact-match and human/formal equivalence separately; reproduce Table 16 with fixed token/compiler calls.

Verdict: **released benchmark/model make partial evaluation possible; the data-generation and training claims are not directly reproducible**.

