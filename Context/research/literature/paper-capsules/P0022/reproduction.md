# P0022 Reproduction audit

## Frozen source

- PDF: arXiv:2601.14027v1, downloaded 2026-07-16 to `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0022-numina-lean-agent/paper.pdf`.
- SHA-256: `0ad6b600dd7f0c53753215103df43582aa012e2b93ae05e82dd4ce9a60e4899d`.
- Skill extraction workspace: `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0022-assets/`.

## Paper-reported contract

- Claude Code + Claude Opus 4.5 controller; all calls strictly sequential; internet search disabled.
- Lean-LSP-MCP, LeanDex (Lean v4.26.0), Loogle/local search, Gemini-3-Pro-Preview Informal Prover (20 iterations, three verifier passes), Discussion Partner.
- Putnam 2025 formal statements from Seed-Prover 1.5; default approximately $50/problem, A5 $1,000, B6 $300.
- Brascamp-Lieb case: less than two weeks intermittent collaboration, >8,000 Lean lines, ~70 new objects.

## Available

The PDF gives the architecture, tool roles, sequential/no-web constraint, Putnam success matrix, timing/code-length tables, B4 refinement-vs-independent comparison, and qualitative Blueprint/subagent case.

## Missing or risky

- No exact Lean/Mathlib commits, Putnam artifact hash, prompts, API snapshots, temperatures, token caps, or compiler timeouts.
- No repeated runs, seeds, confidence intervals, per-tool call counts, retrieval quality, or raw trajectories.
- Baseline timings/results are not stated to be rerun in the same environment.
- The repository URL is given in the abstract, but the paper does not map a commit or release to the reported run.
- Closed Claude/Gemini/GPT-5.2 dependencies make exact replay expensive and stochastic.

## Minimum faithful rerun

1. Freeze the repository commit, Lean toolchain, Mathlib/Putnam statements, model API snapshots, prompts, and no-web policy.
2. Reproduce the 12-task binary success table under one fixed token/compiler budget and at least three seeds.
3. Implement deterministic switches for retrieval, Informal Prover, Discussion Partner, subagent, Blueprint, and statement editing.
4. Record every tool call, diagnostic, file diff, Blueprint revision, token, compiler call, dollar cost, and stop reason.
5. Add human semantic review for any statement change and report code quality/maintainer acceptance separately from kernel success.

## Verdict

**High difficulty and high confounding.** The architecture is reproducible in principle, but v1 is a capability demonstration rather than a complete experimental artifact.

