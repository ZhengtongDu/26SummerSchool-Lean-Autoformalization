---
paper_id: P0033
title: "M2F: Automated Formalization of Mathematical Literature at Scale"
arxiv: "2602.17016v1"
read_with: "read-paper"
date_read: "2026-07-16"
---

# M2F

## 个人评价

M2F 是原 P01 的直接竞争工作，且比“编译器反馈修补”更完整：它把 statement compilation、proof repair、provenance 和 lexicographic accept/revert 统一起来。真正可发表的方向只能是 representation/semantic gate、严格 matched-budget ablation 或开放 trajectory benchmark；不能再把局部 compiler patch 当核心 novelty。

## 论文信息

- 作者：Zichen Wang et al.
- 版本：arXiv:2602.17016v1，2026-02-19
- 完整分析：[P0033 analysis](../../../Context/research/literature/paper-capsules/P0033/analysis.md)
- 论文环境：Lean `v4.26.0-rc2`，Mathlib commit 未在正文给出

## 摘要

M2F 将长篇数学文档转为带 provenance 的可编译 Lean project。Stage 1 生成并修复声明 skeleton；Stage 2 在固定 signatures 下修复 proofs。VeriRefine 只接受使编译错误或 holes 严格下降的局部 patch。

## 核心贡献

1. project-scale knowledge compilation。
2. verifier-certified accept/revert primitive。
3. matched-statement proof repair protocol 与 FATE-H 评估。

## 关键图

![M2F pipeline](attachments/read-paper-p0033-m2f/figure-1-p003.png)

## 方法

Section 4.2 定义目标对：Stage 1 先降低总 error，再降低局部 error；Stage 2 先保持 zero error，再降低 `sorry` 数量。每次 patch 经 `VerifyFile`，失败则回滚。Stage 2 使用 `R=10`, `C=21`，可 replan 和 split oversized files。

## 数据与结果

Table 2：479 页 -> 241 files, 4,116 declarations, 153,853 LoC，875/875 audited holes closed，PSR 100%。Table 5：FATE-H 100题，M2F 96%，+31 declaration lemma map 97%，Seed-Prover 1.5 80%。

## 消融与成本

Table 4 的 one-shot 在 Real/Convex/Paper 为 45.45/63.94/46.15；full 为 100/100/100，但每个 corpus 只取一个固定文件。Appendix C 的 Stage 2 tokens 达 Real 140M、Convex 308M；LSP 查询不计入 oracle calls。

## 局限

- 公共 M2F 仓库没有完整系统实现、prompt/config/log。
- 论文环境与公开 artifact 的 Lean/Mathlib revisions 不一致。
- 外部 baseline 未匹配 verifier/token budget。
- provenance audit 是筛选 gate，不是独立全量语义测试。

## 总结

复用 VeriRefine 的小型可审计核心，作为 P01/P10 baseline；把 pilot 限制在 Lean-GAP 20-50 个目标，固定所有调用与 token 预算，先测 architecture effect。
