# P0031 Reproduction audit

Access date: 2026-07-16.

## Paper environment

- Lean: `4.22.0-rc4` (Sections 3.1 and 5).
- Mathlib revision: `unknown`.
- Lean-Interact revision: `unknown`.
- LeanExplore index/revision: `unknown`.
- Training: LoRA rank 32, alpha 64, dropout 0.1; AdamW; LR `1e-4`; effective batch 8; max length 2048; bf16; up to 15,000 steps (Appendix B, Table 7).
- Inference decoding and seeds: `unknown`.

## Dataset, checked separately

- Primary release: `https://huggingface.co/datasets/uw-math-ai/APRIL`.
- Frozen revision checked: `4e3075279b4aedfb28fe435d08a8caf76272586d`.
- Status: public, ungated, Apache-2.0; complete archive and per-type JSONL files exist.
- Blocking mismatch: release card has 258,103 rows, versus 260,125 in PDF Appendix A Table 4. The release has 22,786 multi-line examples versus 24,786 in the paper.
- Before any experiment, record actual line counts and hashes for every JSONL and rebuild the theorem-level split audit from `src_hash`.

## Models, checked separately

- `gAPRIL-w-exp`, revision `cef473fef29744994a1a0f207d57d0ce5f09fcbd`, and `gAPRIL-wo-exp`, revision `b3efe5230b73d9cae2017c03f1f978c7fbae0ab6`, are downloadable Goedel-8B models.
- The headline finetuned Qwen3-4B checkpoint is not identified by the paper's release links.

## Code and supplement, checked separately

- Training/evaluation repository: not linked by the paper, arXiv page, or dataset card; `unknown`.
- Supplement: appendices are bundled in the 18-page PDF; no independently versioned supplement found.

## Minimal faithful reproduction

1. Freeze the HF dataset revision and regenerate exact row/source/error-type statistics.
2. Build Lean 4.22.0-rc4 with a pinned Mathlib commit obtained from authors; do not substitute current Mathlib silently.
3. Reproduce one base model and one LoRA model with the Appendix B settings.
4. Evaluate exactly one output per case with no retry/search; log full output, compile command, timeout, error and elapsed time.
5. Add a real-error external test and fixed-budget iterative baseline before using the result for an Agent claim.

Overall difficulty: **medium-high**. Dataset access is easy; exact paper reproduction is blocked by environment and release drift.

