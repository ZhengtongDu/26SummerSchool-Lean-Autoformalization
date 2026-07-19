---
paper_id: P0015
title: "MathlibPR: Pull Request Merge-Readiness Benchmark for Formal Mathematical Libraries"
arxiv: "2605.07147v2"
read_with: "read-paper"
date_read: "2026-07-16"
---

# MathlibPR

## 个人评价

MathlibPR 把“已经 build-pass，但是否值得合入”变成了可复现任务，是 P07/P09/P10 必须面对的评价层。最重要的负结果不是某个模型分数低，而是几乎所有系统都识别不了 `not_merge_ready`；仓库访问也没有自动解决这一点。

## 论文信息

- 作者：Zixuan Xie、Xinyu Liu、Shangtong Zhang
- 版本：arXiv:2605.07147v2，preprint
- PDF：26 页，SHA-256 `e43e14a5c37b850b5a0daf037e0bd41bb808688368e8e82f6860f3fbe37bd1b9`
- 完整分析：[P0015 analysis](../../../Context/research/literature/paper-capsules/P0015/analysis.md)

## Skill 工作流

工作区为 `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0015-mathlibpr`。PDF 已用 `pdftotext -layout` 读取；抽取器得到 1 个 Figure、8 个关键整页和 manifest。Figure 1、Tables 2-5、Appendix 的 agent workflow、timeouts、retry、compute 和 input caps 已目视核对；精选资产位于 `attachments/read-paper-p0015-mathlibpr/figures/`。

## 核心结论

1. 数据集有 15,895 个 build-passing snapshots（11,409 MR / 4,486 NMR）和 3,687 个同 PR 配对。
2. 最强 prompt-only Stage-3 balanced accuracy 只有 36.0%，NMR recall 2.3%。
3. Codex Stage-3 balanced accuracy 52.0%，但 MR/NMR recall 为 92.0/12.0%，本质上仍强烈偏向正类。
4. 同 PR 的早期/最终版本排序也接近随机，说明系统不是只被跨 PR 外观差异干扰。

![Dataset construction](attachments/read-paper-p0015-mathlibpr/figures/figure-1-p004.png)

![Main results](attachments/read-paper-p0015-mathlibpr/figures/fullpage-p007.png)

## 未决缺口

历史合入标签混合技术质量与时机/弃置等社会因素；release 没有 raw predictions 或内部 construction pipeline。需要专家技术标签、统一阶段样本、同预算 agent 对比和 class-balanced calibration。
