# P0037 Reproduction audit

## Frozen source

- PDF: arXiv:2510.10815v4 / ICLR 2026, downloaded 2026-07-16 to `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0037-drift/paper.pdf`.
- SHA-256: `cb102b0ce137f8cbc58e78b4fd3d46ff99c97f2c8daf8592f0b207248ab0ebb3`.
- Extracted text and manifest: `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0037-drift/` and `.../read-paper-p0037-assets/`.

## Paper-reported contract

- BGE-M3 on Mathlib 4.7, four 32GB GPUs, one epoch, batch 32/device, LR `5e-6`, query/passage length 1,024.
- Five verified Putnam decomposition demonstrations.
- Top-1 dependency per subquery; deduplicate; illustrative budget `m=3`.
- Frontier temperature 0.7; Goedel max 16k/top-p 0.95; pass@1 seed 42, pass@10 seeds 42-51.
- ProofNet/MiniF2F Lean 4.18; ConNF Lean 4.7; TC and BEq+ evaluation.

## Available

The paper names code/model repositories and provides detailed retriever hyperparameters, model roles, prompt composition, seed protocol, benchmark sizes, and ablations. This is sufficient for a close open-retriever replay and a partial end-to-end rerun.

## Missing or risky

- Exact Git/Hugging Face revision and all benchmark artifact hashes are not named in the PDF.
- GPT-4.1, DeepSeek-V3.1, and Claude-Opus-4 API snapshots and full prompts are externally versioned.
- No complete dollar/token/wall-clock accounting; Claude pass@10 is missing for cost.
- Closed-model contamination on ConNF cannot be ruled out.
- BEq+ tool/version and theorem-normalization details must be pinned to compare exact rates.

## Minimum faithful rerun

1. Pin the open retriever checkpoint, library declarations, Jixia extraction, and benchmark examples by SHA-256.
2. Reproduce Table 1 with identical top-k/subquery accounting before generation.
3. Freeze formalization prompts, seeds, model snapshots, Lean projects, and BEq+ version.
4. Reproduce zero-shot/DPR/DRIFT plus no-Illustrate/no-Decompose controls under matched prompt-token budgets.
5. Release per-item subqueries, premises, illustrations, candidates, TC/BEq traces, and costs.

## Verdict

**Medium-high difficulty.** Open retrieval artifacts make the core contribution testable; exact autoformalization numbers remain dependent on closed models and historical formal environments.

