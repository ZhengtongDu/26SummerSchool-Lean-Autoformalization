---
paper_id: P0035
title: "The Faithfulness Gap: Certifying Semantic Equivalence Between Natural-Language and Formal Mathematical Statements"
arxiv: "2606.16541v1"
read_with: "read-paper"
date_read: "2026-07-16"
---

# The Faithfulness Gap / BPF

## 个人评价

BPF 是当前最重要的 novelty collision：它已经把“typecheck 但语义漂移”的问题、probe 证据、预算路由和 downstream reranking 组合成一个明确框架。因此原 P03 必须停止。论文真正留下的开放问题是：在可复现的自然错误集上，如何降低 entailment-oracle 成本并处理 convention drift；这比再做一个 embedding critic 更有价值。

## 论文信息

- 作者：Noor Islam S. Mohammad, Tamim Sheikh
- 版本：arXiv:2606.16541v1，2026-06-15
- 状态：MusIML Workshop at ICML 2026
- 项目级分析：[P0035 analysis](../../../Context/research/literature/paper-capsules/P0035/analysis.md)

## 摘要

论文提出 Bidirectional Provability Fingerprinting：从自然语言生成 counterfactual probes，以 Lean entailment 结果构造 forward/backward fingerprint，再输出连续 faithfulness score。CPG、Equivalence Spectrum、APBA 和 FGD 分别覆盖探针生成、阈值、预算路由和 reranking。

## 核心贡献

1. 把语义忠实建模为双向 consequence neighborhood。
2. 用 CPG 生成针对量词、假设、结论和类型漂移的对照 probes。
3. 用 APBA 将 32 个均匀 probes 压到约 9-10 个达到相近检测率。
4. 提出 DRIFTBench 和 FGD，但公开性与计数需要审计。

## 关键图

![BPF pipeline](attachments/read-paper-p0035-faithfulness-gap/figure-1-p002.png)

Figure 1 是完整 pipeline；PDF p.6-p.7 页面也已保存，便于检查 Table 1/2/4。

## 背景与问题

Appendix C 的 Extreme Value Theorem 例子给出三个均可 typecheck 的 statement：缺少非空假设、量词反转和正确版本。后两者可被 prover 关闭，却不忠实。

## 方法

Section 4 的 BPF 对每个 probe 询问 `F -> P` 和 `P -> F`；Section 5 的 CPG 产生 drift-specific probes；Section 7 的 APBA 根据 witnessability 路由预算；Section 9 的 FGD 以 `E` 对候选 formalizations rerank/re-prompt。Appendix A 给出 theorem proofs，但其 closure/witnessability assumptions 必须单独检验。

## 实验

Table 2 的 BPF+CPG F1=0.91、Det@3%FPR=0.896；加 APBA 后成本从 26x 降到 8x，检测率 0.894。Wild split 384 对中，BPF 与专家 kappa=0.77。Figure 11 中 drift rate 从 19.4% 降到 10.3%（m=4）和 8.7%（m=8）。

## 局限

- Table 1 行和为 2,132，不是摘要宣称的 2,183。
- 30 秒/probe 的 oracle 有约 0.07 unknown 率；63% false positives 来自 oracle 不完整。
- convention drift 对普通 probes 不可见，只能靠结构测试。
- 官方网页审计时没有实际 code/data 下载。

## 总结

把 BPF 作为 P07/P10 的强制 baseline和 P03 的停止证据。下一步应做开放、固定版本、自然错误集上的成本-准确率重测，而不是重复其框架命名。
