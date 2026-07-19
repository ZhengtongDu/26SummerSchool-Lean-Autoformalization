---
paper_id: P0017
title: "A Minimal Agent for Automated Theorem Proving"
arxiv: "2602.24273v3"
read_with: "read-paper"
date_read: "2026-07-16"
---

# A Minimal Agent for Automated Theorem Proving

## 个人评价

AxProverBase 是 P10 最直接的基线与 novelty threat：它用 proposer、compiler/reviewer、memory 和 optional tools 构成很小的 agent，并通过自底向上比较指出 compiler feedback 与 memory 的收益大于 search。它没有给出严格的 equal-token/equal-compiler-call 因果消融，所以评价科学仍有空间，但“再做一个最小 Lean agent”已经不成立。

## 论文信息

- 作者：Borja Requena、Austin Letson、Krystian Nowakowski、Izan Beltran-Ferreiro、Leopoldo Sarra
- 版本：arXiv:2602.24273v3，ICML 2026
- PDF：45 页，SHA-256 `ef73030c7513cc930fc80a0fa58c7912204656b10e132e848974236d2008bce3`
- 完整分析：[P0017 analysis](../../../Context/research/literature/paper-capsules/P0017/analysis.md)

## Skill 工作流

按 `read-paper` skill 运行 `prepare_read_paper_workspace.py` 后，权威工作区为 `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0017-minimal-agent`。PDF 经 `pdftotext -layout` 生成 3,096 行文本；抽取器得到 8 个 Figure、8 个关键整页、manifest 和 snippets。首页、架构图、组件消融、模型/成本图、主结果表、worked trace、错误分类与附录成本页均已回到 PDF 目视核对。

现有 `Context/research/literature/paper-capsules/P0017/` 四份文件已经完整覆盖 34 项、复现与资产审计，内容与本次 v3 PDF 哈希和页码一致，因此未覆盖重写。

## 核心结论

1. 最终系统使用 Claude Opus 4.5、32k thinking、最多 50 iterations；PutnamBench/FATE-M/H/X/LeanCat pass@1 为 54.7/98.0/66.0/24.0/59.0%。
2. 组件消融中 compiler feedback 最大、memory 第二、search 较小；self-managed context 比五次完整历史约多证明 7%，总成本约低 20%。
3. 论文报告 token 与估算成本，但缺少统一 wall-clock、compiler-call 和 frozen retrieval accounting。
4. reviewer 只检查作弊/statement preservation，不评估 NL statement 的语义忠实性。

![Minimal-agent architecture](attachments/read-paper-p0017-minimal-agent/figures/figure-1-p001.png)

![Component ablation](attachments/read-paper-p0017-minimal-agent/figures/figure-2-p005.png)

## 未决缺口

精确实验 code revision、Mathlib/benchmark commits、API model snapshot、temperature/top-p、raw trajectories、reviewer calibration 与 frozen LeanSearch/Tavily results 未报告。P10 必须用同 base model、token、compiler calls、tool calls 和 wall-clock 做 paired factorial ablation。
