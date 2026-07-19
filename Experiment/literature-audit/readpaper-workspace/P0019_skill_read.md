---
paper_id: P0019
title: "Mechanic: Sorrifier-Driven Formal Decomposition Workflow for Automated Theorem Proving"
arxiv: "2603.24465v1"
read_with: "read-paper"
date_read: "2026-07-16"
---

# Mechanic

## 个人评价

Mechanic 的题眼是“formal decomposition”：错误 formal proof 不被整篇丢弃，也不在原长 context 中无限 patch，而是用 Lean `sorry` 保留结构并抽出 local theorem。思路清楚，但实验规模小、代码与运行细节缺失，效率 claim 需要严格复现。

## 论文信息

- 作者：Ruichen Qiu, Yichuan Cao, Junqi Liu, Dakai Guo, Xiao-Shan Gao, Lihong Zhi, Ruyong Feng
- 版本：arXiv:2603.24465v1，2026-03-25；PDF 标注 Under review
- Lean：4.26.0；Mathlib/server/index revisions 未说明
- 完整分析：[P0019 analysis](../../../Context/research/literature/paper-capsules/P0019/analysis.md)

## 摘要与贡献

Reasoner 生成 informal proof，Prover formalize，Lean feedback 触发 Sorrifier。Sorrifier 每次只替换最内层 primary error，直到得到可编译但含少量 `sorry` 的 proof；再从每个 `sorry` 的 tactic state 生成 self-contained subgoal，经 Lean syntax 和 Verifier semantic checks 后递归解决并 `apply` 回原 proof。

## 关键图表

![Formal decomposition](attachments/read-paper-p0019-mechanic-sorrifier/figure-1-formal-decomposition.png)

![Workflow](attachments/read-paper-p0019-mechanic-sorrifier/figure-2-workflow.png)

![Sorrify extract assemble](attachments/read-paper-p0019-mechanic-sorrifier/figure-3-sorrify-extract-assemble.png)

## 原文例子

Figure 3 的 `step2 : b = c` type mismatch 被替为 `sorry`，从 tactic state 抽出带必要 hypotheses 的新 theorem，证明后用 `apply` 装回。Appendix B.1 还展示 false inequality：若 subgoal 本身逻辑不可能，Verifier 应阻止递归并回到整条 proof strategy。

## 实验设置与结果

Putnam 2025 12 题、IMO 2025 选 4 题（排除 geometry P2），Gemini-3.1-Pro-Preview 同时做 Reasoner/Verifier/Prover，Lean 4.26.0，LeanDex + Loogle。16 轮 informal refinement（每轮 3 次 verification），formal 最多 4 轮修复。Putnam 解 11/12，11 题平均 114 min、$18.5、656 lines、14 lemmas；IMO 难题时间约为 Seed 的三分之一。

Table 3 显示 informal proof 对 A2 等难题关键，但简单 A1 增加成本；替换成较弱模型后只解决 A1。没有 Sorrifier、subgoal extraction 或 retrieval 的独立 ablation。

## 局限与复现

- 竞赛样本极小且 baseline 多来自原报告。
- 代码/仓库 URL、run logs、seeds、model/API snapshot 未找到。
- subgoal equivalence 只由 LLM Verifier 检查，没有专家标注。
- cost/latency 受闭源模型价格、parallelism、tool revisions 影响。

## 总结

Mechanic 是 P01/P06 的 formal-decomposition 前驱；后续工作应在固定预算下比较 restart、local repair 和 decomposition，并把 dropped-premise rate、subgoal equivalence、critical-path latency 纳入指标。
