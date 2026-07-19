---
paper_id: P0038
title: "OpenProver: Agentic and Interactive Theorem Proving with Lean 4"
arxiv: "2607.09217v1"
read_with: "read-paper"
date_read: "2026-07-16"
---

# OpenProver

## 个人评价

OpenProver 的价值是把 agent state 设计得可观察、可恢复、可交互：Whiteboard 记短计划，Repository 保存长 lemma/失败尝试，独立 Workers 探索，Verifier 不看 Worker CoT。它是 P10 的直接 architecture foil，但单张结果表不足以证明哪个部件有效。

## 论文信息

- 作者：Matěj Kripner, Milan Straka；Charles University
- 版本：arXiv:2607.09217v1，2026-07-10；repository citation 指 CICM 2026
- 代码：`https://github.com/Kripner/openprover`，MIT，审计 commit `e200251b...`
- 完整分析：[P0038 analysis](../../../Context/research/literature/paper-capsules/P0038/analysis.md)

## 摘要与贡献

Planner 读取 theorem 与 memory summaries，产出 action list；Workers 并行执行 proof/lemma/counterexample/literature tasks；Verifier 独立审查每个 Worker；Lean items 必须通过 `lean_verify` 才能写入 Repository。系统支持 interactive TUI、autonomous mode、resume 和可选 Lean formalization。

## 关键图表

![OpenProver loop](attachments/read-paper-p0038-openprover/figure-1-openprover-loop.png)

![Pseudocode](attachments/read-paper-p0038-openprover/figure-2-pseudocode.png)

![ProofNet results](attachments/read-paper-p0038-openprover/table-2-proofnet-results-p005.png)

## 方法与工具

Planner actions 包括 `spawn`、`read_items`、`write_items`、`write_whiteboard`、`submit_proof` 等；Workers 可调用 `lean_verify`、`lean_search`（LeanExplore）和 `lean_store`。Algorithm 2 每步并行执行 action 并把输出追加 history。Manual mode 可逐批接受或拒绝 Planner actions，并中断 Worker/Planner。

## 实验设置与结果

ProofNet 185 formal theorems，100k tokens/problem，autonomous mode。Kimi K2.5 linear rollout 36.8%，OpenProver 57.3%；Leanstral 21.1% -> 28.1%。Baseline 允许 unlimited Lean verification，但与 OpenProver 共用 token budget。

## 局限与复现

- 无 component ablation，无法分离 planner、parallelism、verifier、memory、retrieval。
- 未报告硬件、worker count、prompt/model endpoint、seeds、wall time、token/Lean call logs。
- PDF 未冻结 185 item manifest；当前 ProofNet port 为 Lean 4.27，可能晚于 paper run。
- LLM Verifier 的 natural-language correctness 没有人工验证。

## 总结

将 OpenProver 作为 P10 必须击穿的公开 baseline；下一步应在相同 endpoint、tokens、parallelism 下做 no-memory/no-verifier/no-retrieval/no-parallel ablations，并报告 solve cost 与 trace-level failure taxonomy。
