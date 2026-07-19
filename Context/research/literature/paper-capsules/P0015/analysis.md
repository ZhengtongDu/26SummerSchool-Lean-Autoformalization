# P0015 - MathlibPR

> Evidence boundary: findings below are from arXiv:2605.07147v2, 26-page PDF, SHA-256 `e43e14a5c37b850b5a0daf037e0bd41bb808688368e8e82f6860f3fbe37bd1b9`, downloaded and visually audited on 2026-07-16. Dataset/release facts are a separate audit of Hugging Face revision `35a6127940e917e701e4113ba05da73502aa86e0`.

## 1. Citation and version

Zixuan Xie, Xinyu Liu, and Shangtong Zhang. *MathlibPR: Pull Request Merge-Readiness Benchmark for Formal Mathematical Libraries*. arXiv:2605.07147v2 [cs.LO], 13 May 2026 (first version 8 May 2026).

## 2. Publication status

Preprint; the inspected PDF does not claim an accepted venue.

## 3. Problem definition

Given a Mathlib4 PR snapshot that already passes Lean build checks, predict whether that snapshot is merge-ready. `merge_ready` is the accepted version; `not_merge_ready` is an earlier build-passing snapshot later revised or a build-passing snapshot from a PR never accepted. The label is snapshot-level, not a claim that the PR can never merge (Section 3.1).

## 4. Why the problem matters

Kernel/build success only establishes formal validity. Mathlib maintainers also judge naming, documentation, local structure, API fit, proof readability, imports, and overlap/generalization. The review queue is a practical bottleneck, so a benchmark that removes trivial compile-failure shortcuts is valuable (Introduction).

## 5. Inputs and outputs

- **Input:** cumulative PR diff, changed-file and first-order import context, compact naming/style/documentation digests; Stage 2 adds linter/import/location/doc/API diagnostics; Stage 3 adds PR title/description.
- **Agent input:** the same package plus read-only inspection of a detached repository snapshot.
- **Output:** JSON verdict (`merge_ready`, `not_merge_ready`, `uncertain`), scalar probability/score, confidence, eight axis labels, strengths, blockers, minimal changes, and repository checks used.

## 6. Formalization granularity

PR snapshot-level review, with a paired earlier/final snapshot from the same merged PR for revision-progress analysis. It is not a theorem-proving or patch-generation task.

## 7. Lean/Mathlib version

Examples are historical Mathlib4 commits; the manifest stores snapshot and diff-base SHAs and reconstruction metadata. Exact toolchain/Mathlib state is per snapshot, not one global version. The paper does not report a single benchmark-wide Lean release.

## 8. Dataset construction

From 33,444 closed Mathlib4 PRs available 5 April 2026, retain 24,172 with Lean-file changes, recover build-passing branch states from historical checks, and reconstruct cumulative diffs. The final manifest has 15,895 snapshots from 12,063 PRs: 11,409 merge-ready and 4,486 not-merge-ready, plus 3,687 within-PR pairs (Table 1; Figure 1).

![MathlibPR construction pipeline](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0015-mathlibpr/figures/figure-1-p004.png)

## 9. Train/dev/test split

The benchmark is evaluation-only; no train/dev split is defined. Prompt-only models run on the full benchmark. Repository-scanning agents run on balanced 500/500 subsets sampled with seed 42; separate stage-specific configs are released and memberships are not identical.

## 10. Contamination controls

The prompt withholds reviewer comments, discussions, PR pages, git history, and merge outcome; agents cannot use network or git history. This prevents direct outcome lookup but does not audit whether model pretraining contained Mathlib PR code or historical labels. Labels also include non-technical abandonment/timing effects.

## 11. Method

The paper proposes a staged evidence protocol and a fixed JSON review schema over eight axes: documentation, naming, local structure, file placement, imports, proof readability, API fit, and overlap/generalization. Stage 1 gives code-local evidence; Stage 2 adds diagnostics; Stage 3 adds stated intent. Prompt-only LLMs and read-only repository agents are compared.

## 12. Agent state, actions, observations and tools

- **State:** one snapshot prompt and a fresh detached checkout per sample.
- **Actions:** read files, search names/imports/nearby declarations, assess rubric axes, and emit JSON.
- **Observations:** diff/context, diagnostics, PR intent, repository text, and schema/runtime validity.
- **Restrictions:** no edits, builds, lints, git history, network, PR pages, or remote API access. Sessions are isolated per sample.

## 13. Retrieval component

There is no learned retrieval model. Agents may perform local read-only `Read`, `Glob`, and restricted shell searches; packaged prompts include first-order import context. The benchmark tests whether repository inspection helps, not retrieval recall or ranking.

## 14. Verifier/compiler feedback

Build passing is a construction precondition, not an inference signal. Stage 2 diagnostics are evidence (lint/import/location/documentation/API), and schema validation marks malformed/timeout outputs invalid. Diagnostics can be locally backfilled for accepted snapshots when historical checks are unavailable.

## 15. Memory

None across samples: every model/agent sample runs in a fresh process. Within-sample memory is only the current prompt and files inspected. The release does not evaluate persistent review memory.

## 16. Search/planning

Review is a bounded read-only inspection workflow, not theorem search. Agents choose what files/patterns to inspect; there is no planner ablation, tool-call budget report, or learned repository navigation policy.

## 17. Reward or selection signal

No training reward. Historical maintainer acceptance supplies the binary reference; the model's scalar merge-readiness score supplies AUROC/ranking. `uncertain` is valid output syntax but counts as an error for class recall and balanced accuracy.

## 18. Baselines

Prompt-only: DeepSeek-R1-Distill-Qwen, Qwen3-8B, Goedel-Prover-V2-32B, Kimina-Prover-Distill-8B. Agents: Codex with GPT-5.4 and Claude Code with Claude Sonnet 4.6. Stages 1-3 vary evidence, not model architecture.

## 19. Metrics

AUROC on scalar scores; merge-ready recall and not-merge-ready recall; balanced accuracy (mean recall); valid-output rate; Stage-3 prediction distribution; concern-axis frequencies among uncertain outputs; and within-PR pairwise accuracy/mean score delta.

## 20. Main quantitative results

Table 2 (percentages) gives Stage 3 prompt-only results: DeepSeek AUROC 52.4, MR recall 69.8, NMR recall 2.3, balanced accuracy 36.0, valid 92.9; Qwen 48.4/48.3/0.0/24.1/97.0; Goedel 53.1/1.7/0.2/1.0/13.5; Kimina 51.6/0.0/9.0/4.5/11.3. Agents on the 500/500 subset: Codex 61.3/92.0/12.0/52.0/99.9; Claude Code 66.0/38.0/12.0/25.0/56.4. Thus even the reliable Codex mostly predicts merge-ready and rarely catches negative snapshots.

![Main results and prediction breakdown](../../../../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0015-mathlibpr/figures/fullpage-p007.png)

## 21. Ablations

The primary ablation is evidence staging. DeepSeek balanced accuracy rises 18.1 (Stage 1) -> 32.4 (Stage 2) -> 36.0 (Stage 3), but NMR recall remains 3.5 -> 3.0 -> 2.3. Qwen never recognizes NMR. Agent repository access does not close the gap. Within-PR analysis (Table 5) is near chance: DeepSeek 38.0/52.5/51.1% across S1/S2/S3; Qwen 50.4/51.3/49.1%.

## 22. Cost and compute

Open-weight models run with vLLM: Qwen/Kimina on one H100 (approximately 15/24 hours per full stage); DeepSeek/Goedel on two A100 80GB GPUs (48-72 hours per stage). Codex and Claude agents run remotely from a CPU host (approximately 30 and 80 hours per stage on 500/500). Per-sample caps: model 180s, Claude 300s, Codex 900s. No token price or matched compute comparison is reported.

## 23. Failure taxonomy

Output failures are invalid JSON/schema, timeout, prose instead of review JSON (Goedel), Lean code instead of JSON (Kimina), malformed JSON (Claude), or systematic class bias (Codex predicts merge-ready). Substantive concerns are grouped by the eight rubric axes. Historical labels also mix technical defects with abandonment and reviewer availability.

## 24. Semantic-faithfulness evaluation

Not a semantic theorem benchmark. Merge-readiness is a socio-technical proxy derived from historical maintainer decisions, not expert re-labeling of every axis. A `not_merge_ready` label can reflect timing or abandonment, so it is not a pure code-quality truth.

## 25. Code/data availability

Hugging Face release `MathlibPR/MathlibPR` at revision `35a6127940e917e701e4113ba05da73502aa86e0` (audited 2026-07-16) includes full stage manifests, six 500/500 subsets, pair data, prompt materializers, evaluation scripts, sanitized Codex/Claude/API harnesses, schemas, docs, and aggregate CSV/JSON artifacts. It omits raw prediction dumps, caches, transient workspaces, and internal preprocessing. License is Apache-2.0. Reconstructing prompts still requires a local Mathlib checkout.

## 26. Reproduction difficulty

**Medium-high.** The release is unusually complete, but exact historical repository revisions, backend model snapshots, remote API behavior, and omitted preprocessing/raw predictions remain external dependencies. Agent and prompt-only sample sets are not identical across stages.

## 27. Strongest contribution

It turns the otherwise invisible "builds but should not merge" distinction into a reproducible snapshot/pair benchmark with explicit abstention, structured axes, and staged context.

## 28. Strongest limitation

Historical merge outcome is a noisy proxy for reviewer judgment, while the agent subset is small and unbalanced relative to the full benchmark. Very low NMR recall means headline balanced accuracy can hide a near-always-positive policy.

## 29. Claims not supported by experiments

- The benchmark cannot establish that an automated reviewer can replace maintainers; the authors explicitly position it as advisory.
- Richer context and repository access do not generally improve negative detection under the reported models, but this is not a causal statement about all tool designs.
- Historical labels do not isolate technical merge blockers from social/timing factors.
- Within-PR pairs indicate preference signal potential, not a trained reward model's effectiveness.

## 30. Direct implication for my project

P07 should treat MathlibPR as a merge-readiness/quality slice separate from proof success and preserve its three-way output protocol. P09 can use the eight axes as a repository-coherence rubric. P10 needs class-balanced metrics, abstention accounting, and matched agent budgets rather than a single success rate.

## 31. Possible reusable implementation

Reuse the manifest's snapshot/diff-base/pair fields, stage-gated context materializer, JSON schema, diagnostics taxonomy, and paired scoring. Add expert adjudication of technical vs social negatives, calibration/test separation, and per-axis confusion matrices.

## 32. Novelty threat to each candidate project

| Project | Threat | Reason |
|---|---:|---|
| P01 BoundaryPatch | low | No proof repair; only review of already build-passing changes. |
| P02 Sketch2Lean-IR | low | No statement generation or IR. |
| P03 LeanSpec-Critic | medium | Structured review/semantic axes are adjacent, but not NL/formal equivalence. |
| P04 ProvableForm | low | No provability or formalization selection. |
| P05 AdaRetrieve | low | Local repository inspection, not learned premise retrieval. |
| P06 PatchMem | medium | Snapshot/pair data can become a supervised patch-quality memory signal. |
| P07 DynAlignBench | high | Strong benchmark precedent for dynamic, versioned evaluation labels. |
| P08 LemmaMiner | low | No lemma discovery. |
| P09 RepoCoherence | critical adjacency | Eight axes directly operationalize repository/library coherence. |
| P10 AgentEvalLean | high | Fresh-session agent protocol, cost, validity, and failure accounting are close baselines. |

## 33. One experiment this paper makes necessary

Use the released within-PR pairs to compare single-agent, multi-agent, and retrieval-augmented reviewers under equal model, token, tool-call, and wall-clock budgets. Report class-balanced recall, calibrated AUROC, abstention utility, per-axis agreement with expert labels, and whether the final accepted snapshot receives a higher score than its earlier sibling.

## 34. Questions or contradictions requiring cross-paper checking

1. Can P0039's dependency-depth features predict MathlibPR review failures or only proof failures?
2. Does P0036's cell-level compiler/semantic matrix suggest a better schema for technical vs social merge blockers?
3. How much of Codex's 92% MR recall is a prior induced by the 500/500 subset and prompt wording?
4. Are local backfilled diagnostics distributed differently from recovered historical checks?
5. Can reviewers distinguish a technically bad but eventually merged PR from a socially abandoned but technically sound one?
6. Which stage-specific subset overlap is sufficient for paired stage comparisons, given memberships differ?
