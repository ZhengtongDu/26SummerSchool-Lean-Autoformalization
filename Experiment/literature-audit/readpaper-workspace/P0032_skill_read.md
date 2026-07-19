---
paper_id: P0032
title: "APOLLO: Automated LLM and Lean Collaboration for Advanced Formal Reasoning"
arxiv: "2505.05758v5"
read_with: "read-paper"
date_read: "2026-07-16"
---

# APOLLO

## 个人评价

APOLLO 是 repair-centric agent 最强的直接 comparator 之一：它保留 LLM 已写对的证明结构，把失败 block 变成 `sorry` subgoal，并在 cheap automation 之后才重新调用 LLM。最大的解释风险是整套系统同时改变 localization、solver access、递归预算与 sampling，headline gain 不能归因于单一模块。

## 论文信息

- 作者：Azim Ospanov, Farzan Farnia, Roozbeh Yousefzadeh
- 版本：arXiv:2505.05758v5，NeurIPS 2025
- Lean：4.17.0；仓库 manifest 固定 Mathlib `5269898d...`
- 代码：`https://github.com/aziksh-ospanov/APOLLO`，MIT
- 完整分析：[P0032 analysis](../../../Context/research/literature/paper-capsules/P0032/analysis.md)

## 摘要与贡献

APOLLO 将 invalid whole proof 依次经过 Syntax Refiner、Sorrifier、Auto Solver、recursive LLM Re-Invoker 和 Proof Assembler。每个剩余 `sorry` 都成为 local sublemma；系统在最大深度 $r$ 内递归，最终只接受无 `sorry`/`admit` 的 Lean proof。论文同时报告 accuracy、sample budget 和 token budget。

## 关键图表

![Whole proof vs APOLLO](attachments/read-paper-p0032-apollo-lean-collaboration/figure-1-whole-proof-vs-apollo.png)

![APOLLO framework](attachments/read-paper-p0032-apollo-lean-collaboration/figure-2-apollo-framework.png)

![Main results](attachments/read-paper-p0032-apollo-lean-collaboration/tables-2-3-main-results-p008.png)

## 方法与原文例子

Sorrifier 读取 REPL source locations，删除 invalid line/block 或插入 `sorry`，直到文件可编译。Auto Solver 尝试 `hint`、`nlinarith`、`ring_nf`、`simp` 等；未关闭目标再 top-32 请求 LLM。Appendix F 的 `mathd_algebra_332` 例子含 6 个失败 block，Auto Solver 关闭 4 个，另外 2 个经一次递归后完成并重新组装。

## 实验设置与结果

miniF2F-test 244 题，Lean 4.17.0，8 x A5000、128 CPU cores。Goedel-SFT 64.7% -> 65.6%，mean samples 25,600 -> 362；Kimina 70.8% -> 75.0%；o3-mini 3.3% -> 40.2%；o4-mini 7.0% -> 46.7%。PutnamBench 由 10/658 提升到 11/658，并减少 token。

Table 4 显示 Kimina 最重要的是 LLM reinvocation + AutoSolver；o4-mini 还强依赖 syntax normalization。Sorrifier/Assembler 被视为不可移除，所以 causal ablation 并不完整。

## 局限与复现

- 总 budget 随递归 branching 变化，Appendix B 有两种统计口径。
- 许多 baseline 数字来自原论文，缺同环境 rerun。
- 未报 seeds、重复次数、per-item traces 与 compiler-call counts。
- 对 base sketch 质量敏感；错误 high-level strategy 很难修。
- tree-search integration、real repository failures 尚未评测。

## 总结

P01 应把 APOLLO 列为 launch-gate baseline，并用固定 tokens/compile calls 比较 full rewrite、raw feedback、APOLLO block repair 与 typed local edit。P06 需要证明 persistent patch replay 超过 APOLLO 的 within-proof recursive state。
