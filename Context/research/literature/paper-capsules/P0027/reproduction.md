# P0027 Reproduction audit

## Frozen source

- PDF: arXiv:2510.23637v2, downloaded 2026-07-16 to `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0027-textual-structural-premise/paper.pdf`.
- SHA-256: `f9fb8649762fb15d7ce924c0bd4ebcd7c5d217d912d98df3d6bc53fe81be4fbc`.
- Text extraction: `conda run -n dzt pdftotext -layout .../paper.pdf .../paper.txt`.
- Skill extraction workspace: `Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0027-textual-structural-premise/`.

## Paper-reported contract

- LeanDojo Mathlib benchmark at commit `29dcec074de168ac2bf835a77ef68bbe069194c5`; official random split.
- ReProver ByT5-small baseline; two-layer RGCN initialized from ByT5, six-model ensemble and EMA.
- InfoNCE with all other premises as negatives; proof-dependency edges excluded during transductive training.
- Final settings: hidden 1024, dropout 0.256, edge dropout 0.142, batch 1024, 120 epochs, three A6000 GPUs.
- Test metrics: R@1/R@10/MRR; headline full ensemble `17.98/50.04/0.4095`, EMA `18.31/50.33/0.4140`.

## Available

The PDF specifies graph node/edge types, RGCN update, state-query construction, loss, training hyperparameters, baseline, main table, ablations, graph statistics, and approximate hardware/training times. The extraction/training repository is linked.

## Missing or risky

- Exact Lean toolchain, preprocessing commands, checkpoint, random seeds, and repository commit are not frozen.
- The random split can share families and temporal dependencies; novel/time splits are explicitly left for future work.
- Full model changes objective, negative sampling, EMA, and ensembling relative to the baseline; graph causality is therefore unresolved.
- No downstream prover, proof-rate, latency, or memory evaluation is reported.
- The PDF repository path contains `lighweight`; verify that branch/path before automating a checkout.

## Minimum faithful rerun

1. Pin LeanDojo/ReProver and the Mathlib commit, then reproduce the 440,487-node graph and source-order accessibility mask.
2. Train matched text-only and graph models with fixed seeds, including InfoNCE/all-negative, EMA, and ensemble controls.
3. Select by validation Recall@10 and report R@1/R@10/MRR on random, novel, and creation-time splits.
4. Log edge-type ablations, graph statistics, inference latency, memory, and nearest-neighbor examples.
5. Feed each retriever's top-k premises into a fixed LeanHammer/ReProver backend to measure end-to-end proof-rate transfer.

## Verdict

**Moderate reproduction difficulty, weak causal evidence.** The implementation recipe is compact and resource requirements are manageable, but a fair rerun must add text-only objective controls and realistic splits that the paper omits.
