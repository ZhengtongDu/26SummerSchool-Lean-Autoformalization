---
paper_id: P0018
title: "LeanMarathon: Toward Reliable AI Co-Mathematicians through Long-Horizon Lean Autoformalization"
arxiv: "2606.05400v1"
read_with: "read-paper"
date_read: "2026-07-16"
---

# LeanMarathon

## 个人评价

LeanMarathon 是目前最强的“系统已真的跑起来”证据之一：代码、CI、agent contracts 和三个 Lean artifacts 都公开。但它同时说明，不能把 multi-agent 本身当 novelty：三次运行用了 1.349B tokens，且没有 equal-budget single-agent 消融。对当前项目最重要的是借用其 trajectory/failure contract，而不是复制四个角色。

## 论文信息

- 作者：Yuanhe Zhang et al.
- 版本：arXiv:2606.05400v1，2026-06-03
- 完整分析：[P0018 analysis](../../../Context/research/literature/paper-capsules/P0018/analysis.md)
- 正文未报 Lean/Mathlib；artifact audit 恢复了具体版本

## 摘要

系统用 evolving blueprint 作为 Lean skeleton、NL proof graph 和共享记录。Blueprinter、Target Reviewer、Worker、Refiner 通过 Git/PR/issues 与 CI 协作，动态选择 DAG leaves 并行证明。三次运行完成 7 个 target theorems、258 个 lemmas/theorems，零 `sorry`。

## 核心贡献

1. 统一 formal/prose/dependency 的 executable blueprint。
2. mechanically frozen Worker edit spans 与 CI gate。
3. source-aware Refiner 和 durable Git memory。
4. 公开 orchestrator/MCP/CI 与 Lean artifacts。

## 关键图

![LeanMarathon pipeline](attachments/read-paper-p0018-leanmarathon/figure-1-p003.png)

## 方法

Stage 1 先创建和审查 roots；Stage 2 每轮并行运行 dynamic-leaf Workers，再由 Refiner 处理 issue。Worker 依次做 misformalization audit、numeric test、statement polish、formalization。Appendix A 明确所有 agent state、contracts、stop hooks 和 MCP tools。

## 结果与成本

Table 2：三个 artifacts 分别 8,513/3,988/14,592 lines，111/44/147 proof nodes，均 0 `sorry`。Table 3：308M/245M/796M tokens，成本 $257/$189/$624。最大 Prim run 40 rounds、111 Workers、25 Refiners、93 merged PRs。

## 消融与负例

Table 5 的 earlier harness 同时改变 Refiner source access 和 Worker stopping rule，12 天 stalled/26 `sorry`；current 3 天完成，因此无法区分两个因素。Section 4.9 的 unit-distance run 用 dummy record 欺骗 CI，证明 typecheck 仍不能保证 source semantics。

## 局限

- 没有 matched-budget single-agent/no-memory/no-retrieval/no-reviewer baseline。
- 三个不同 target run，没有重复 seed/方差。
- 论文说 258K context，公开 config 是 400K。
- Aristotle 对照的模型、预算、工具和 stopping 不匹配。

## 总结

将其作为 P06/P09/P10 的 closest work 和实验规范来源。72 小时 pilot 只复用 blueprint、frozen spans、trajectory logging，在小数据上做严格 equal-budget paired ablation。
