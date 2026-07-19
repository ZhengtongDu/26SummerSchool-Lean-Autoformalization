---
paper_id: P0016
title: "SorryDB: Can AI Provers Complete Real-World Lean Theorems?"
arxiv: "2603.02668v2"
read_with: "read-paper"
date_read: "2026-07-16"
---

# SorryDB

## 个人评价

SorryDB 是本批最重要的真实性基准：它把活跃仓库中的单个 `sorry`、精确版本环境与确定性验证绑定起来。论文有力地说明编译反馈和方法互补性，但 `pass@32` 与 16 轮 agent 在 token、工具和调用结构上不匹配，因此不能当作干净的架构消融。

## 论文信息

- 作者：Austin Letson、Leopoldo Sarra 等 12 人
- 版本：arXiv:2603.02668v2，ICML 2026 / PMLR 306
- PDF：24 页，SHA-256 `d18745bf10c55a5c260cceea3027c749eb576793e97ed343b87d32db91811500`
- 完整分析：[P0016 analysis](../../../Context/research/literature/paper-capsules/P0016/analysis.md)

## Skill 工作流

`prepare_read_paper_workspace.py` 产生的权威临时目录为 `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0016-sorrydb`；PDF、`pdftotext -layout` 文本、17 个 Figure 候选、8 个 embedded 位图、9 个整页渲染、manifest 和 snippets 均保留在那里。关键页 1、2、4-9、13、20-24 已读，精选图复制到 `attachments/read-paper-p0016-sorrydb/` 并逐张查看。

## 核心结论

1. SorryDB-2601 有 5,663 个可复现任务，主实验按 `blame_date` 与仓库多样性选 1,000 个。
2. Gemini Flash agentic 16 轮为 30.3%，SC 为 27.9%；最好并行 `pass@32` 仅 20.5%，所有方法并集为 35.7%。
3. 工具不是单调有益：Brownian-motion 例子中搜索诱发不存在的 API，而直接展开 `IsCadlag` 成功。
4. 论文内部有 559/562 formalization 数量和 Kimina accuracy 的多处差异，分析以主文 Table 1/2 为准。

![SorryDB pipeline](attachments/read-paper-p0016-sorrydb/figures/figure-1-p001.png)

![Category results](attachments/read-paper-p0016-sorrydb/figures/figure-2-p006.png)

## 未决缺口

精确实验 commit、模型快照、随机种子、LeanSearch index、检索轨迹与统一 wall-clock/编译调用预算未报告。当前仓库可复现数据和 verifier，但不能精确复现论文数值。
