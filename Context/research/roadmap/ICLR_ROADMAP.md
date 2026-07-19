# ICLR 项目路线图

## 推荐主项目

**AgentEvalLean：固定预算下的 Lean Agent 因果评测。** 论文 novelty 来自可复现的因果实验契约及其组件级结论，包括 negative result；不能宣称设计了一个新的 Agent topology。

## 备选项目

1. **AdaRetrieve：** 若 adaptive router 在成本或稳健性上优于固定 local/global/graph retrieval，则升格；P0014/P0026/P0027 已完成 baseline 审计。
2. **Sketch2Lean-IR：** 若 P01 在不增加 SO 的前提下给出稳定 TS 增益，则升格。
3. **DynAlignBench：** 若 P03 获得可靠标签，并出现系统排序或成本结论反转，则作为配套 artifact 或独立论文。

## 停止投入的项目

独立的 P03 critic、宽泛的 P09 repository coherence、泛化的 P01 local repair、泛化的 P06 memory 和 P08 lemma mining 当前均停止或 reserve。除非新的证据清除 collision，它们只能作为 baseline 或实验因子出现。

## 论文边界

### 一篇论文的边界

P10 同时包含 statement、真实 hole 与 repository proof 三个任务层。P02 是表示因子，P05 是检索因子；主张是因果评测契约与组件效应，而不是三种独立方法。

### 两篇论文的边界

论文 A：P10 的 Agent 因果评测。  
论文 B：在 P02 表示或 P05 adaptive retrieval 中二选一，前提是对应 pilot 有独立的主效应与不同的 hypothesis。不得把同一张 ablation 表拆成两篇文章。

## 每周里程碑

| 周数 | 交付物 | 退出条件 |
|---:|---|---|
| 0 | 冻结合同与未决字段 | YAML/JSON/CSV 校验通过；pilot manifest 不缺 source hash |
| 1 | P01/P03 数据与语义 preflight | Lean image 构建成功；完成 5-item dry run；专家协议确认 |
| 2 | P01 pilot 与 paired analysis | 形成 TS/SO/TO/BF 表和内部 raw trajectory |
| 3 | P02 环境与 index preflight | 100 个任务环境均可构建；index hash 固定 |
| 4 | P02 pilot | 完成 exact one-hole verifier 与成本-成功率曲线 |
| 5 | P03 benchmark v0.1 | 完成 60 条专家标注、裁决与 UNKNOWN policy |
| 6 | 在 100-200 个任务上运行完整 P10 factorial | 所有条件使用同一模型与预算；没有 hidden retry |
| 7 | 跨层分析 | 完成 paired bootstrap、McNemar、成本与 failure taxonomy |
| 8 | artifact freeze 与论文初稿 | 10% 独立重跑通过；图表均从 raw log 自动生成 |

## 关键路径

1. 精确的环境、数据源与许可证 checksum。
2. 语义标注协议与互斥的数据划分。
3. 具有完整 trajectory schema 的单 Agent 迭代基线。
4. 对 retrieval、memory、reviewer 与 parallel 进行 matched-budget 计量。
5. 独立重跑与 raw artifact 发布。

步骤 1-3 任一延迟都会阻断对 Agent architecture 的有效结论；继续扩展 related work 不会解除这些阻塞。

## 必需 baseline

- single-shot generation；
- single-agent iterative compiler feedback；
- cheap deterministic tactics/automation；
- 无 retrieval；
- 固定局部 retrieval；
- 最强 global/graph retrieval，包括 LeanSearch v2、LeanHammer 以及环境允许时的 P0027；
- 无 memory 与 free-text memory；
- 若启用 P06 因子，则加入 verified patch replay；
- 无 reviewer 与 reviewer/semantic gate；
- 在相同总预算下比较 sequential 与 parallel。

## 必需 ablation

feedback、retrieval、memory、reviewer、representation 和 parallelism 必须能独立开关。报告全部任务与成功集合上的 paired analysis；包含每种信号的移除、fixed versus adaptive stop，以及 version-mismatch/negative-transfer 测试。

## 缺失证据

- P0014 Lean Refactor 已完成精读，但其 strategy bank/checkpoint 没有公开可固定的 artifact。
- P0011/P0036 的精确 semantic oracle release 与专家标签。
- P0035 DRIFTBench 的数据发布与计数核对。
- 所有 baseline 的 model endpoint snapshot，以及 token/cost 账本。
- MathlibPR 中 technical 与 social label 的分离。
- SorryDB/VeriSoftBench 的跨版本稳健性曲线。

## 结果冻结条件

在满足以下条件前，不冻结结果，也不写 superiority claim：

- 每个 item 都有 source、environment 与 checksum metadata；
- train/calibration/test 的 source group 完全互斥；
- 所有条件使用同一基础模型、temperature、sampling、token/compiler/tool/wall-clock 预算；
- trajectory 包含重复 query、无效调用、循环与 stop reason；
- semantic audit 和 UNKNOWN 标签已经完成；
- 已计算 paired confidence interval 与 success-set overlap；
- 10% 独立重跑在预先声明的区间内复现主指标；
- 论文声称涉及的 novelty collision 已全部解决或明确降格。

## 论文提纲

1. 引言：为什么 pass rate 与 Agent architecture 轶事不足以构成证据。
2. 对现有 Lean Agent/benchmark contract 的审计。
3. 统一的 state/action/semantic/budget schema。
4. 冻结的 benchmark strata 与 contamination control。
5. Factorial intervention protocol。
6. 结果：paired effect、成本前沿与 semantic transition。
7. Failure taxonomy 与 negative result。
8. Reproducibility artifact、局限性与结论。
