---
paper_id: P0009
title: "Process-Driven Autoformalization in Lean 4"
arxiv: "2406.01940v2"
read_with: "read-paper"
date_read: "2026-07-16"
---

# Process-Driven Autoformalization in Lean 4

## 个人评价

PDA 最值得保留的是 first-error process supervision：Lean 在 proof 中定位的首个失败位置，比最终 compile/fail 更适合训练 verifier。不过它仍以 compilation 为核心指标，语义一致性只做小样本人评；因此它是 compiler-feedback baseline，不是 semantic certificate。

## 论文信息

- 作者：Jianqiao Lu, Yingjia Wan, Zhengying Liu, Yinya Huang, Jing Xiong 等
- 版本：arXiv:2406.01940v2，2024-10-14，PDF 标注 `Work in progress`
- 形式系统：Lean 4 REPL；Mathlib revision `3cecb82`，精确 Lean release 未说明
- 完整分析：[P0009 analysis](../../../Context/research/literature/paper-capsules/P0009/analysis.md)

## 摘要与贡献

论文发布 FormL4：14,250 train、950 random test、970 basic test、967 real test。每个 Mathlib-derived item 同时含 formal/NL statement 与 proof，并附 theorem environment。PDA 用 Lean 的 first error location 构造 process labels，训练 PSV，再让 verifier 和 compiler 联合筛选数据继续训练 autoformalizer。

主要贡献是：（1）proof-augmented Lean4 autoformalization dataset；（2）PSV/OSV 对照；（3）RFT、VEA 与 combined feedback loop；（4）小规模 human semantic audit。

## 关键图表

![PDA overview](attachments/read-paper-p0009-process-driven-autoformalization/figure-1-pda-overview.png)

Figure 1 清楚显示 statement 本身可被 Lean 接受，但附带 proof 暴露 type mismatch；这就是 process label 的来源。

![Main results](attachments/read-paper-p0009-process-driven-autoformalization/table-4-main-results-p008.png)

![Human evaluation](attachments/read-paper-p0009-process-driven-autoformalization/table-6-human-eval-p010.png)

## 方法

FormL4 的 informalization 采用三步 prompt：翻译 statement、解释 Lean proof steps、再写不含 Lean 名称的独立 NL proof。Mistral-v0.3-7B 先做 full-parameter SFT。OSV 把最终 outcome 广播给每个 step；PSV 把 first error 前后分别标为 correct/incorrect。VEA 用 verifier 选训练样本，RFT 只保留真实 compile-success，RFT+VEA 合并两者。

## 论文例子

Figure 1 的 `coe_min` 例子把 non-negative real coercion 翻错；Lean statement 可解析，但 `NNReal.coe_mono.map_min` 的 proof 出现 type mismatch。这个例子说明 proof probe 能发现一部分 statement 问题，但不能保证与 NL 语义完全一致。

## 实验设置与结果

训练使用 8 x A100 40GB、AdamW、2 epochs、batch 128、LR $5\times10^{-6}$；verifier 为 1 epoch、batch 512、LR $2\times10^{-6}$。RFT+VEA greedy compile rate 为 Random 27.43、Basic 35.67、Real 26.87，高于 baseline 21.89/28.76/23.72。PSV+ 在三 split 的 MP1 均高于 OSV+。

60 例人评中，proof-valid records 为 0.75，invalid 为 0.50；enhanced 0.80 vs baseline 0.78 未显著，Real split 只有 0.30。compiler feedback 是有用 proxy，但语义瓶颈仍在。

## 局限与复现

- 精确 Lean toolchain 未报告，训练/评测代码与 checkpoints 未公开。
- README 和 PDF result snapshot 不一致。
- 全量数据没有 semantic dedup/audit，人工质量检查样本小。
- 没有把 statement-only、proof context、diagnostic 与 first-error label 逐项消融。

## 总结

把 PDA 纳入 P01/P02 的 process-feedback baseline；复用 FormL4 schema 与 first-error label，但必须在独立自然错误集上把 compile success、boundary localization 和 semantic faithfulness 分开评估。
