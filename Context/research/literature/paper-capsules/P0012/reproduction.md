# P0012 Reproduction audit

## Frozen source

- PDF: arXiv:2606.25363v1, downloaded 2026-07-16 to `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0012-theoremgraph/paper.pdf`.
- SHA-256: `c3053f07fc0fd2d8137648f0a65fbe02fb3a59e3a1e6e39077893b53e5abc07d`.
- Skill extraction workspace: `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0012-assets/`.

## Paper-reported contract

- Informal graph: arXiv math LaTeX, deterministic/heuristic/notation extractors, 500-paper judge sample.
- LeanGraph: elaborator-level Lean 4 extraction, typed edges, 25 projects.
- Slogans: Qwen3-235B generation chain; Qwen3-Embedding-8B, 4096-dimensional normalized vectors; GPT-5.4 judge at cosine >=0.8.
- MathlibQR fair-810; statement-only v4.30/v4.29 autoformalization; auxiliary SDPO query policy and citation recovery.

## Available

The PDF reports schemas, edge types, scale counts, judged match protocol, graph/search ablations, and release/license information. Existing TheoremGraph/LeanGraph endpoints and Hugging Face metadata can support a partial replay.

## Missing or risky

- Exact extractor/API repository revision, Mathlib project commits, arXiv snapshot hash, and full prompts are not specified.
- Most slogan and judge calls use closed models; full 11.7M-scale regeneration is expensive.
- Public judged release is license-filtered to 23,399 candidates, not the full 100,799 labels.
- Informal edge ground truth is unavailable; LLM judge agreement is not formal verification.
- Auxiliary retrieval comparisons use unequal candidate expansion and an uncontrolled web baseline.

## Minimum faithful rerun

1. Freeze a small, license-compliant arXiv/Lean slice and publish source hashes.
2. Re-run deterministic/heuristic/notation extraction and independent human/LLM adjudication with edge labels preserved.
3. Recreate slogan embeddings and blueprint Hit@1/10 using a fixed open model where possible.
4. Reproduce MathlibQR Config A-F and transfer to MathlibMPR under equal candidate/token budgets.
5. Add kernel/BEq verification for any link promoted to proof memory; report exact/inexact/wrong separately.

## Verdict

**High difficulty as a full rebuild; medium for a controlled slice.** The graph schema is reusable, but scale, licensing, closed models, and evolving Lean snapshots make headline counts hard to independently reproduce.

