# P0015 Reproduction audit

## Paper-reported contract

- Construct labels only from build-passing Mathlib4 PR snapshots; hide reviewer comments, outcome, git history, and remote PR metadata.
- Materialize three stage-specific prompts with deterministic character caps and a fixed JSON schema.
- Evaluate prompt-only models on 15,895 examples; evaluate Codex/Claude agents on released 500/500 seed-42 subsets in fresh read-only sessions.
- Count `uncertain` and invalid outputs as recall errors; compute AUROC only on schema-valid scores.
- For paired analysis, rank the accepted final snapshot above the earlier build-passing snapshot from the same PR.

## Release verification

- **Source:** <https://huggingface.co/datasets/MathlibPR/MathlibPR>
- **Access date:** 2026-07-16
- **Observed revision:** `35a6127940e917e701e4113ba05da73502aa86e0`
- **License:** Apache-2.0
- **Present:** all three full manifests, six agent subsets, 3,687 pairs, prompt/schema assets, input materializer, scoring tools, sanitized API/Codex/Claude harnesses, docs, and paper-facing aggregate artifacts.
- **Absent by release design:** raw prediction dumps, local caches/workspaces, internal dataset-construction preprocessing, and backend model snapshots.

## Missing settings and risks

- Model serving revisions/checkpoints and API snapshots beyond display names.
- Full raw outputs and per-sample tool traces used for Tables 2-5.
- Exact historical diagnostic recovery/backfill provenance for every item without reconstructing the release.
- Token counts and monetary cost; hardware for remote agent inference.
- A held-out expert re-annotation separating technical blockers from social/timing labels.
- Identical stage membership for all agent comparisons; released stage subsets overlap but differ.

## Minimal faithful rerun

1. Pin the release revision and a complete Mathlib4 checkout with historical commits available.
2. Run the published materializer for one stage and verify hashes of prompts/schema/digests.
3. Freeze one model serving revision, temperature, request retry/repair policy, and timeouts exactly as the chosen harness documents.
4. Use one released subset unchanged and persist every prompt, file/search action, final JSON, validation error, runtime, and token count.
5. Recompute MR/NMR recall, balanced accuracy, valid rate, AUROC, prediction distribution, and pairwise ranking.
6. For scientific claims, add an expert-labeled disjoint subset and compare historical labels to technical review labels.

## Reproduction risk

**Medium-high:** benchmark input and scoring are public and versioned, but exact paper inference and dataset-construction history cannot be reconstructed from the sanitized release alone.

