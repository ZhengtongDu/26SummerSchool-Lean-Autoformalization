---
paper_id: P0028
title: "Lean-GAP: A Dataset of Formalized Graduate Algebra Problems"
arxiv: "2606.02588v1"
read_with: "read-paper"
date_read: "2026-07-16"
---

# Lean-GAP

## 个人评价

Lean-GAP 是当前最适合立即启动的 statement/semantic pilot 数据源：它有 430 个双人审阅 formal statements 和明确的 Lean/Mathlib pin。它的真正贡献不是 Codex 的 95.5% any-pass，而是证明“可 elaboration”与“语义忠实”之间仍有很大距离，并提供了可复查的负例。

## 论文信息

- 作者：Seewoo Lee et al.
- 版本：arXiv:2606.02588v1，2026-05-20
- 状态：preprint
- 环境：Lean `v4.29.1`，Mathlib `5e932f9`
- 完整分析：[P0028 analysis](../../../Context/research/literature/paper-capsules/P0028/analysis.md)

## 摘要

论文从 Dummit-Foote 的 1,966 个习题中构建 430 个经过 contributor/maintainer 双人审阅的 Lean 4 graduate algebra statements。评估五个 single-shot 模型和一个 Codex compiler loop，分别报告 elaboration 与 LLM semantic judge 结果。

## 核心贡献

1. PDF/Mathpix -> rewrite -> Lean -> CI -> semantic review 的可扩展流程（Section 3、Figure 1）。
2. 430 条可用的 graduate algebra formal statement 数据。
3. C1-C11 suspicious-pattern 检测，以及真实语义错例。

## 关键图

![Review workflow](attachments/read-paper-p0028-lean-gap/figure-1-p004.png)

## 方法与数据

每个 exercise 先重写成自包含命题，再生成带 `by sorry` 的 Lean declaration。PR 经 GitHub CI elaboration 后由 maintainer 检查语义。模型比较覆盖所有 1,966 exercises，但 gold semantic review 只覆盖 released subset。

## 实验

Table 1：GPT-5 any-pass 44.1%，Gemma 11.9%，Goedel 36.2%，Qwen 21.5%，DeepSeek 5.4%，Codex loop 95.5%。Table 3：GPT-5 judge faithful/partial/unfaithful/vacuous 为 45.1/46.8/5.9/2.2%，Codex 为 51.2/38.4/5.8/4.6%。

## 原文负例

Section 5.2 展示两个重要问题：List fold 的逆序方向错误，以及原书缺少 `n >= 2` 导致 Lean 的 Nat subtraction 让形式化命题变假。Appendix A.5 还给出离散赋值环例子：Codex 能 elaboration，却没有表达正确的定义和量词结构。

## 局限

- Codex 有 compiler retries，不能与 single-shot 直接比较。
- Opus 4.7 judge 未用专家大规模校准。
- 无 train/dev/test 或 contamination split。
- Kaggle 需账户，原始扫描/OCR pipeline 不公开。

## 总结

P02/P07 应以 430 gold subset 做 72 小时 pilot；P10 将 C1-C11 与 semantic labels 作为 failure taxonomy。任何 agent claim 都必须与 equal-budget single-shot/iterative baseline 分开。
