---
paper_id: P0031
title: "Learning to Repair Lean Proofs from Compiler Feedback"
arxiv: "2602.02990v2"
read_with: "read-paper"
date_read: "2026-07-16"
---

# Learning to Repair Lean Proofs from Compiler Feedback

## 个人评价

APRIL 是目前最直接的 compiler-feedback proof-repair dataset：它把错误 proof、error line/message、local goal state 和 corrected proof 对齐，且按 original theorem 分组切分。其价值主要在数据 schema 与 error taxonomy；single-shot synthetic mutation 的数字不能直接外推到真实 agent trajectories。

## 论文信息

- 作者：PDF 首页列 Yiran Wang 等；arXiv metadata 列 Evan Wang，作者记录冲突。
- 版本：arXiv:2602.02990v2，2026-03-13；PDF 页眉写 VerifAI-ICLR 2025，年份 metadata 冲突
- Lean：4.22.0-rc4；PDF 18 页
- 完整分析：[P0031 analysis](../../../Context/research/literature/paper-capsules/P0031/analysis.md)

## 摘要与贡献

APRIL 从 Herald、Lean Workbook、NuminaMath-Lean 的 39,492 个正确 theorem 编译出错误 mutation，保留四类：theorem、tactic、single-line、multi-line。错误经 Lean 编译器过滤，再由 DeepSeek 生成 explanation/fix suggestion。模型做 LoRA SFT，输入错误证明和 diagnostics，输出 corrected proof（可选自然语言解释）。

## 关键图表

![APRIL pipeline](attachments/read-paper-p0031-learning-to-repair-lean-proofs/figure-1-april-pipeline.png)

![Mutation types](attachments/read-paper-p0031-learning-to-repair-lean-proofs/figure-2-mutation-types.png)

![Main repair results](attachments/read-paper-p0031-learning-to-repair-lean-proofs/table-2-repair-results-p008.png)

![Dataset split audit](attachments/read-paper-p0031-learning-to-repair-lean-proofs/tables-4-6-splits-p013.png)

## 方法与例子

Theorem mutation 替换 declaration；tactic mutation 在同类 tactic 中替换 1-3 处；line/multi-line mutation 让模型补回被删除代码。Figure 1 的数据流强调：correct proof -> mutation -> compile diagnostics -> LLM explanation/fix -> paired repair record。

## 实验设置与结果

PDF 统计 260,125 erroneous proofs（train 249,027 / validation 9,263 / test 1,835），当前 HF revision 审计为 258,103，存在 2,022 行 drift。Qwen3-4B base 1.1%，fine-tuned joint 27.4%，repair-only 31.2%；Goedel-8B 34.6%，Kimina-8B 31.9%。single-shot、无 search/retry。

## 局限与复现

- 所有 test error 都是 synthetic mutation；没有 human/agent-generated external test。
- Mathlib/LeanInteract/LeanExplore revisions、Qwen checkpoint、inference decoding 和 seeds 不完整。
- compile success 不评 edit locality、proof intent、explanation faithfulness。
- HF/PDF 数据数量冲突，复现前必须冻结 revision。

## 总结

APRIL 适合作为 P01/P06 的 error-conditioned training/patch-memory substrate。任何 agent claim 都应补 real-failure transfer、fixed-budget iterative baseline 和 per-error causal ablations。
