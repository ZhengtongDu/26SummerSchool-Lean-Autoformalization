# AI4Math 暑校研究报告

**审计日期：** 2026-07-16  
**AAAI 工作锚点：** LeanSpec-MVCL-Retrieval  
**推荐主项目：** P10 AgentEvalLean，重构为固定预算下的因果评测

## 执行结论

Deep Research 报告适合作为候选课题生成器，但其原始排序不能直接执行。对论文 PDF、代码仓库、数据集和版本的独立审计表明，研究对象存在稳定层级：

`编译/类型 -> 语义忠实性 -> 可证明性 -> 仓库一致性 -> 库治理`。

现有论文没有在相同基础模型、token 预算、编译调用数、wall-clock 和 temperature 下，证明多 Agent 架构优于单 Agent 迭代基线。这是仍然成立且价值最高的缺口。因此，推荐工作应是一篇带三个互补 pilot 的评测论文，而不是再设计一个按角色分工的 Lean Agent。

## 研究图景

### Autoformalization 与语义

FormalAlign（P0010）结合 CE 与对比式对齐，但主要依赖合成扰动，且核心实现未能在审计 revision 中验证。P0011 说明 paraphrase 不稳定常是无法编译或 API 使用错误；两边均能编译时，BEq+ 下往往仍等价，但该检查器并不完备。P0036 显式区分 TS/SO/TO/BF，发现反馈可以修复 type-only 失败，同时制造 semantic-only 漂移。BPF（P0035）提出基于 probe 的忠实性检查，但数据发布和统计计数仍有审计问题。FormalRx（P0041）已包含诊断、定位和修正，因此独立的 LeanSpec critic 没有足够 novelty。

### 检索

LeanDojo/ReProver（P0001）支持局部 premise retrieval，但在 novel premises 上明显下降。LeanSearch v2（P0025）证明全局 premise-group retrieval 能迁移到固定 proving loop。DRIFT（P0037）显示 illustrative context 有助于复杂依赖，却会伤害部分低依赖样本。TheoremGraph（P0012）提供 typed graph memory，但对 chained MPR 的迁移为负。LeanHammer（P0026）是最强的符号端到端基线；图/文本 premise selection（P0027）提高了随机划分的 Recall@10，却没有隔离 graph、objective、EMA 和 ensemble 的作用。尚未解决的问题是：何时检索、选何种粒度、何时 abstain。

### Agent 与修复

P0017、P0016、APOLLO（P0032）、Mechanic（P0019）、OpenProver（P0038）、LeanMarathon（P0018）和 M2F（P0033）均展示了 verifier-in-the-loop 工程能力，但它们的预算和组件接口并不匹配。LeanMarathon 的 unit-distance 失败是直接反例：零 `sorry` 和通过 CI 并不保证与原始数学意图一致。

### Benchmark 与维护

Lean-GAP（P0028）提供 430 条两人审核的陈述，并固定 Lean `v4.29.1`/Mathlib `5e932f9`。SorryDB（P0016）提供 5,663 个版本固定的真实 proof hole。VeriSoftBench（P0039）提供来自 23 个仓库的 500 个任务。MathlibPR（P0015）提供 15,895 个 build-passing snapshot 和 3,687 个 PR 内配对。FormalRx-Test 与 Signal-Coverage Matrix 补充了语义诊断。这些是互补切片，不是同一个通用 benchmark。

## AAAI 工作边界

LeanSpec-MVCL-Retrieval 是两阶段、多视图、对比式 retrieval encoder。其冻结的 4B replay10 checkpoint 为 Silver：`MathlibQR` raw nDCG@10 为 .5060，`MathNet` official macro nDCG@5 为 .4979，`MELD` expanded R@1 为 .2741，natural near-miss 为 .4681，corruption 为 .8798。它可复用为 query/reranking 组件，但不是 theorem equivalence、proof-agent planning 或 semantic certification 的证据。ICLR 项目必须保持这一边界，不能把 retrieval 改进重新表述成忠实性改进。

## 候选课题决策

|  排名 | 项目                  | 决定           | 原因                                              |
| --: | ------------------- | ------------ | ----------------------------------------------- |
|   1 | P10 AgentEvalLean   | GO           | 缺口最清晰；负结果同样有价值；72 小时 harness 可行                 |
|   2 | P05 AdaRetrieve     | 条件 GO        | adaptive routing 在静态 retriever 之外仍有空间           |
|   3 | P07 DynAlignBench   | 条件重定义        | 必须包含带 source hash 的自然错误、语义与成本契约                 |
|   4 | P02 Sketch2Lean-IR  | 条件 GO        | 表示效果必须通过 TS/SO/TO/BF 衡量                         |
|   5 | P04 ProvableForm    | 条件保留         | 应是 faithfulness gate 之后的 prover 选择，而非 critic    |
|   6 | P06 PatchMem        | reserve      | 仅保留跨版本 verified replay                          |
|   7 | P08 LemmaMiner      | reserve/stop | benchmark 与 closest work 尚未完全核验                 |
|   8 | P01 BoundaryPatch   | 原始表述 no-go   | 泛化 local repair 已被既有工作占据                        |
|   9 | P09 RepoCoherence   | stop         | 与 M2F/LeanMarathon/MathlibPR/VeriSoftBench 高度重叠 |
|  10 | P03 LeanSpec-Critic | stop         | 与 FormalAlign/BPF/Signal-Coverage/FormalRx 重叠   |

机器可读评分和十项复核字段见 [`project_scores.csv`](../../Archive/research-legacy/project-selection/project_scores.csv)，碰撞证据见 [`novelty_collision.md`](../../Context/research/project-selection/novelty_collision.md)。

## 三个 pilot contract

1. **P01 表示 pilot：** Lean-GAP v7，固定 Lean/Mathlib，比较 raw text、grammar、typed sketch；报告 TS/SO/TO/BF 与专家审核。
2. **P02 verifier/retrieval/repair pilot：** 100 个 SorryDB-2601 任务，按任务固定版本；比较 cheap tactics、无检索、固定检索与 adaptive router，并记录完整 trajectory。
3. **P03 benchmark/semantic pilot：** 与 P01 不重叠的 Lean-GAP 子集，source-group split、cell transition、proofability probe、UNKNOWN/judge disagreement 和专家裁决。

合同分别位于 [`P01`](../../Experiment/pilots/P01/EXPERIMENT_CONTRACT.yaml)、[`P02`](../../Experiment/pilots/P02/EXPERIMENT_CONTRACT.yaml) 和 [`P03`](../../Experiment/pilots/P03/EXPERIMENT_CONTRACT.yaml)。三者均为 `frozen_not_started`；尚未声称任何大规模实验或 preliminary result。

## 失败分类

三个 pilot 共用以下 taxonomy：syntax/parser、unknown identifier/import、typeclass/elaboration、wrong premise/strategy、semantic drift、仅可证明性失败、missing library、version drift、context loss、重复或无效 tool call、error loop、timeout/budget exhaustion、stopping failure、gold-specification issue 和 judge unknown。它比单一 pass rate 更有解释力，且必须写入每条 trajectory。

## 证据与复现

evidence registry 当前包含 41 条带论文位置和项目影响的 claim。每篇 must-read 都有 34 个分析字段和 `read-paper` skill note；repository、data 和 supplement 事实与论文陈述分开保存。verified benchmark matrix、second-tier triage 和 concurrent-work audit 都保留了未决字段。P0014 已完成精读，但其承诺的 strategy bank/checkpoint 尚无可独立固定的 artifact，因此 P05/P06 仍保留该复现风险。

## 立即行动

下一步只做 preflight：检查 checksum、构建环境、运行 5-item dry run，并确认专家标注协议。所有 gate 通过前，不启动完整条件组。第一个决策点是 P01 是否减少 semantic/API failure；第二个是 P02 的 adaptive router 是否改变成本-成功率前沿；第三个是 P03 是否能形成可靠 benchmark artifact。三者的结果决定 ICLR 论文边界。
