---
paper_id: P0036
title: "The Signal-Coverage Matrix: Stratifying Type and Semantic Errors in Statement Autoformalization"
arxiv: "2606.28013v1"
read_with: "read-paper"
date_read: "2026-07-16"
---

# The Signal-Coverage Matrix

## 个人评价

这篇论文最有价值的不是又一个 autoformalizer，而是把“Lean 能否 elaboration”与“statement 是否语义等价”拆成 TS/SO/TO/BF 四个 cell。它证明 TC% 的提升可能主要是 TO -> TS 的类型层恢复，而不是 semantic recovery；但结论高度依赖 Opus/GTED judges 和未公开的 186-item artifacts，不能当作语义证书。

## 论文信息

- 作者：Chengxiao Dai, Zhaokun Yan, Zhanhui Lin
- 版本：arXiv:2606.28013v1，2026-06-26；3rd AI for Math Workshop at ICML 2026
- 形式系统：Lean 4.19.0 + pre-built Mathlib（commit 未报告）
- 完整分析：[P0036 analysis](../../../Context/research/literature/paper-capsules/P0036/analysis.md)

## 摘要与贡献

作者将 elaborator pass/fail 与 semantic judge equivalent/not 交叉成矩阵：TS（true success）、SO（semantic-only）、TO（type-only）、BF（both fail）。在 ProofNet#（186）和 miniF2F-test（244）上比较 Vanilla、Lean-Retry、Sample-Filter、SAF。DeepSeek V4-Pro 的 Vanilla `(TS,SO,TO,BF)=(95,16,61,14)`；Lean-Retry 为 `(131,10,41,4)`，即 23/61 TO 被恢复为 TS。所有方法的 SO 净变化接近零，说明 TC gain 不能直接解释成 faithfulness gain。

## 关键图表

![Signal-coverage matrix](attachments/read-paper-p0036-signal-coverage/figures/figure-1-p002.png)

![Vanilla cell decomposition](attachments/read-paper-p0036-signal-coverage/figures/figure-2-p004.png)

![Transition matrix](attachments/read-paper-p0036-signal-coverage/figures/figure-4-p005.png)

![Cross-model and K-saturation](attachments/read-paper-p0036-signal-coverage/figures/figure-6-p008.png)

## 方法与例子

SAF 让 LLM 输出 typed JSON IR（imports、opens、objects、hypotheses、conclusion），由确定性的约 30 行 translator 生成 Lean；elaboration 失败时只 refine IR。Figure 4 的 Ireland-Rosen exercise 1.30 展示 gold formalization 自身的 harmonic-tail bug，说明 benchmark gold quality 会形成不可消除的 SO floor。Appendix 还列出 `Solvable`/`IsSolvable` 等持久 TO API-name failure。

## 实验与分析

Lean-Retry、Sample-Filter、SAF 的 TC 在 DeepSeek x ProofNet# 分别为 75.8、76.3、75.3%，Opus SF 都约 70%；GTED SF 则只有约 44%，并在 elaborator-feedback outputs 上与 Opus 相差 26-37 个百分点。SAF K-saturation 从 K=0 的 50.5% 升到 K=1 的 72.0%，K=3 为 75.3%，后续收益很小。作者用 10,000 bootstrap resamples、Wilson intervals 和跨六个 model/dataset cells 的线性拟合（$R^2=0.957$）支持 TO recovery regularity。

## 局限与复现

- 语义标签主要由 Claude Opus 4.7/GTED 提供，没有全量专家 gold audit。
- PDF/arXiv source 未提供代码、item outputs、prompts、gold corrections 或 supplementary-script locator。
- Mathlib image、model/API revision、token/硬件/并行成本未冻结。
- 186-item gold 中有两个已发现的 formalization bug，且 GTED 对等价 surface rewrites 可能误报。

## 总结

P07 应把 TS/SO/TO/BF 与 transition matrix 作为 benchmark 最低报告项；P01/P02 需区分 type/API repair 与 semantic correction；P10 应记录 agent feedback 是否救 TO 的同时制造 SO。复现前必须公开 item-level traces、gold hashes 和 judge calibration/test split。
