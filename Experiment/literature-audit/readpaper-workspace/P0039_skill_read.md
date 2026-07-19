---
paper_id: P0039
title: "VeriSoftBench: Repository-Scale Formal Verification Benchmarks for Lean"
arxiv: "2602.18307v1"
read_with: "read-paper"
date_read: "2026-07-16"
---

# VeriSoftBench

## 个人评价

VeriSoftBench 是 P05/P07/P10 的关键 domain-shift 证据：真实验证仓库依赖项目内多跳抽象，Mathlib 专用 prover 的迁移很弱。论文最大的缺口也很明确：curated context 是从 gold proof 提取的 oracle，而 full context 只是大规模截断，中间真正的检索问题没有被测量。

## 论文信息

- 作者：Yutong Xin、Qiaochu Chen、Greg Durrett、Isil Dillig
- 版本：arXiv:2602.18307v1，preprint
- PDF：17 页，SHA-256 `4f60ff2aa402fd936f7a6adce1486e46431f10f8858c010fcd8e0b9508de7065`
- 完整分析：[P0039 analysis](../../../Context/research/literature/paper-capsules/P0039/analysis.md)

## Skill 工作流

工作区为 `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0039-verisoftbench`。PDF 经 `pdftotext -layout`；抽取器输出 6 个 Figure、31 个 embedded 位图、关键整页、manifest。Figure 4 自动裁图不完整，已按 skill 要求改用目视检查后的 `fullpage-p005.png` 回退；Tables 2-5 与 Figures 1/3/5/6 均回到原页核对。

## 核心结论

1. 500 tasks 来自 23 个正式验证仓库；平均 project dependency 从 direct 11.58 膨胀到 transitive 37.93。
2. Gemini curated/full 为 41.0/34.8%，Claude 为 31.2/23.2%，GPT-5.2 为 12.6/10.8%。
3. Goedel full context 为 0%，但只覆盖 44 tasks；不能外推到全 500。
4. transitive dependency 与 full-context success 的 Spearman `r=-0.359`，direct dependency 不显著。

![Task context](attachments/read-paper-p0039-verisoftbench/figures/figure-3-p004.png)

![Full-page evaluation contract](attachments/read-paper-p0039-verisoftbench/figures/fullpage-p005.png)

## 未决缺口

缺少 exact model snapshots、decoding、seeds、tokens/cost、raw trajectories 与完整 truncation policy。Aristotle 结果使用不同的 100-task subset 和 same-file helper exposure，只能单独报告。
