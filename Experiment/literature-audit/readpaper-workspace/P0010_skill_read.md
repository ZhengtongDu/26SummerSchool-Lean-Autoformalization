---
paper_id: P0010
title: "FormalAlign: Automated Alignment Evaluation for Autoformalization"
arxiv: "2410.10135v1"
read_with: "read-paper"
date_read: "2026-07-16"
---

# FormalAlign: Automated Alignment Evaluation for Autoformalization

## 个人评价

这篇论文最有价值的地方，是明确把“Lean 接受”与“源语义忠实”分开；但其实验主要由六类合成扰动定义，代码仓库又缺少训练与评测实现，因此它适合作为便宜 baseline，而不适合作为语义证书。对当前项目的直接结论是：P03 不能再以“首个 NL/Lean alignment critic”包装。

## 论文信息

- 作者：Jianqiao Lu, Yingjia Wan, Yinya Huang, Jing Xiong, Zhengying Liu, Zhijiang Guo
- 版本：arXiv:2410.10135v1，2024-10-14
- 状态：PDF 标注 Work in progress
- 形式系统：Lean 4；精确 Lean/Mathlib 版本未报告
- 项目级完整分析：[P0010 analysis](../../../Context/research/literature/paper-capsules/P0010/analysis.md)

## 摘要

FormalAlign 用 Mistral-7B 同时学习 NL-to-Lean 生成与跨表示对齐，并在推理时平均生成确定性与隐藏表示余弦相似度，用于判断自然语言与 Lean statement 是否对齐。论文在 FormL4 与 miniF2F 的合成错误集上报告较高 precision，但在两个数据集的 AS 上并未超过 GPT-4。

## 核心贡献

1. 将 autoformalization 的语义对齐单独定义为可学习评测任务。
2. 提出生成交叉熵加对比损失的双目标训练，见 Section 3.1、Equations (1)-(2)。
3. 构造六类 statement corruption，见 Table 2，并报告 component ablation，见 Tables 5-6。

## 关键图表

![FormalAlign architecture](attachments/read-paper-p0010-formalalign/figure-2-p003.png)

Figure 2 展示训练和推理路径；PDF p.7 的 Tables 3-4 保存为：

![Main results](attachments/read-paper-p0010-formalalign/fullpage-p007.png)

## 背景与问题

编译器只能确认 formal statement 可接受，BLEU 只能衡量表面接近；Figure 1 的例子表明，一个漏掉变量关系的错误目标仍可能 typecheck。论文因此尝试学习一个无需每例人工检查的 gate。

## 方法

Section 3.1 以正确 NL/Lean 对为正例，以 batch 内不匹配为负例学习对比表示；Section 3.2 用 Equation (3) 的 certainty、Equation (4) 的 cosine similarity，最终按 Equation (5) 平均。它不是 agent，没有检索、记忆、规划或编译器反馈修复循环。

## 原文例子

Figure 1 的 Larky 单位换算题中，候选 Lean statement 将应证明的变量关系改成常数等式；Lean 不报错且 BLEU 很高，FormalAlign 分数则低于阈值。这证明“可编译”不是“忠实”，但只是单个说明性例子。

## 实验

Table 3 的 FormalAlign AS 为 FormL4-Basic 99.21、FormL4-Random 85.85、miniF2F-valid 66.39、miniF2F-test 64.61。Table 5 显示双损失优于任一单损失。Appendix C.2 的 80 例人工研究中，FormalAlign correctness 65%，人类平均 79.58%，Fleiss' kappa 0.49；同一集合还用于选阈值，不能视为纯测试集。

## 局限

- 合成错误分布窄，无法代表真实 generator drift。
- 无明确 dev split 或来源级 contamination audit。
- Appendix C.1 与 Table 7 的 batch size、learning rate 冲突。
- 仓库没有核心训练/评测代码、checkpoint、环境锁或 license。

## 总结

保留为 P07/P10 的 cheap learned baseline 和错误生成器；不把其 precision 当作 semantic certification。必须用独立生成器的自然错误、冻结人工标签和分离 calibration/test 重测。
