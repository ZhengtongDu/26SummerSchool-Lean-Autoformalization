
# 从文献审计到可执行实验：Lean 自动形式化与 Agent 研究计划（修订版）

**版本日期：** 2026-07-16  
**研究起点：** LeanSpec-MVCL-Retrieval 及其多视图数学检索资产  
**近期目标：** 完成暑校汇报所需的研究论证与小规模实验证据  
**中期目标：** 在 2026 年 9 月下旬前形成一条主论文线，并视 pilot 结果决定是否保留第二条方法线

---

## 0. 执行摘要

这项研究最初从一个相当自然的想法出发：继续 LeanSpec 的工作，把自然语言、结构化表示和 Lean 结合起来，再利用 Agent 完成生成、检索、编译、修复和验证。经过 Deep Research 和 Codex 的逐篇核验后，方向发生了一个重要转变。

当前最值得做的，不是再设计一个角色更多、流程更长的 Lean Agent，而是回答一个更基础、也更难被现有文献替代的问题：

> **在基础模型、任务、Lean 环境和资源预算都受到控制的条件下，compiler feedback、表示方式、retrieval、memory、reviewer 和 parallelism 分别带来了什么真实增益？这些增益是提高了语义正确性，还是仅仅消耗了更多 token、编译调用和上下文？**

这条主线暂称为 **AgentEvalLean**。它不是一篇“新 Agent 拓扑”论文，而是一项面向 Lean Agent 的测量与因果评测研究。它需要三类贡献同时成立：

1. 一套能够复现的 matched-resource 实验协议；
2. 若干清楚、最好带反直觉性的组件级实证结论；
3. 可公开的任务清单、环境、轨迹、成本记录和分析工具。

在这条主线之外，仍有两条可能独立成文的方法路线：

- **Sketch2Lean-IR：** 研究 typed sketch 或受限中间表示是否真正减少编译边界错误，同时不引入语义漂移；
- **AdaRetrieve：** 研究 Agent 能否根据 verifier state 和剩余预算决定何时检索、检索何种粒度以及何时停止。

语义 benchmark 不宜在此阶段被当作第三篇论文承诺。它首先是上述实验成立所必需的测量基础；只有在标签可靠、系统排序发生稳定反转、且数据与环境可公开时，才有资格独立包装。

目前已经完成的是文献审计、候选项目筛选和实验合同草案；尚未完成任何可以称为 preliminary result 的大规模运行。下一阶段应先做测量、数据和环境 preflight，而不是同时启动所有 Agent 变体。

---

## 1. 研究从哪里出发

### 1.1 LeanSpec 提供了什么，也没有提供什么

已有 AAAI 工作 LeanSpec-MVCL-Retrieval 的核心能力是多视图数学检索。它把自然语言命题、Lean theorem statement 和结构化 formal view 对齐到一个检索空间，已经在多套 protocol 上形成了较完整的实验资产。冻结的 4B replay10 checkpoint 在若干代表性指标上表现如下：

| 指标 | Frozen 4B replay10 |
|---|---:|
| MathlibQR raw nDCG@10 | .5060 |
| MathNet official macro nDCG@5 | .4979 |
| MELD expanded R@1 | .2741 |
| Natural near-miss win | .4681 |
| Corruption win | .8798 |

这些资产适合继续承担四类角色：query encoding、candidate retrieval、reranking 和 routing feature。它们也能帮助构造 hard negative 或分析失败簇。

但需要保持严格边界：检索表示的改进不能直接被解释为 theorem equivalence、自然语言忠实性、proof-agent planning 能力或多 Agent 架构贡献。尤其不能把“自然语言和 Lean 在 embedding 空间中更接近”写成“该 Lean statement 忠实表达了原命题”。新项目必须增加独立的语义评测，而不是让 LeanSpec 自己同时充当方法和裁判。

### 1.2 为什么 Lean 是一个合适的 Agent 研究环境

Lean 提供了普通语言任务中很少见的闭环：模型可以生成动作，parser、elaborator、type checker 和 kernel 可以立即返回结构化反馈，随后 Agent 可以检索、修复或停止。这使得很多 Agent 概念能够被精确定义：

- **state：** 当前 theorem、local context、goal、error 和剩余预算；
- **action：** 生成、局部编辑、检索、编译、调用 tactic、请求 reviewer、读写 memory、停止；
- **observation：** parser/elaboration error、proof state、kernel result、repository build result；
- **reward 或选择信号：** 有效性、语义忠实性、证明完成度、成本和回归结果。

但 Lean 的可验证性也容易造成一个误区：`lake build` 通过、定理 typecheck、甚至项目中没有 `sorry`，都不自动意味着模型忠实形式化了原始数学内容。文献中的 unit-distance failure 已经说明，语法和内核层面的成功可能与源语义完全脱节。因此，本项目不能把“编译通过率”当作唯一目标。

### 1.3 本项目真正关心的成功层级

后续实验至少要区分以下层级，不能把它们压缩成一个 pass rate：

| 层级 | 要回答的问题 | 典型失败 |
|---|---|---|
| 形式有效性 | Lean 是否能解析、elaborate 和 typecheck？ | syntax、identifier、import、typeclass、coercion |
| 语义忠实性 | 形式陈述是否表达了自然语言或源代码中的原意？ | theorem weakening、变量角色错置、条件丢失、单位或方向错误 |
| 可证明性 | 在固定 prover 和预算下是否能完成证明？ | wrong premise、搜索失败、预算耗尽 |
| 仓库正确性 | 补丁是否只解决目标 hole，且不破坏其他文件与依赖？ | version drift、局部 API 冲突、回归失败 |
| 库级质量 | 结果是否适合维护、复用或合入？ | 冗余 lemma、命名/API 不合理、技术上通过但不可维护 |

AgentEvalLean 的核心价值，正是测量不同组件在哪一个层级起作用，以及它是否把错误从一种形式转移成另一种形式。

---

## 2. 文献审计改变了哪些判断

Deep Research 提供了问题空间、候选课题和 starter paper 队列。Codex 随后对 21 篇 must-read 论文以及若干会改变 novelty 判断的论文进行了完整精读，并把论文结论、代码仓库事实、数据版本和项目假设分开记录。当前材料足以支持项目选择，但还不能被描述为对 120–160 篇相关工作的穷尽式综述；因此，后续应保留一个针对 concurrent work 的小型 watchlist，而不是继续无边界扩张文献。

审计后最重要的结论有五项。

### 2.1 编译成功与语义正确是两个不同问题

FormalAlign、paraphrase robustness、Signal-Coverage、BPF 和 FormalRx 一类工作已经把 statement alignment 推进到相当细的程度。现有证据显示，compiler feedback 可以修复某些类型或 API 错误，但也可能把一个失败样本变成“能够编译却表达了错误命题”的样本。由此可见，任何表示或修复方法都必须同时报告有效性和忠实性。

这直接否定了一个过于简单的研究叙事：不能仅凭 compile rate 上升，就声称 autoformalization 得到了改善。

### 2.2 Retrieval 的作用不是单调的

LeanDojo/ReProver、LeanSearch v2、DRIFT、TheoremGraph、LeanHammer 以及图/文本 premise selection 的结果共同说明：

- retrieval 在依赖复杂、需要新 premise 的任务上可能显著有用；
- 在低依赖或上下文已经足够的任务上，额外检索可能造成噪声；
- local theorem、global premise group、dependency graph 和 illustrative context 是不同的检索单元；
- 固定 top-k 并不是显然合理的策略；
- 增加 context 长度不等于增加有效信息。

因此，仍然存在一个较清楚的方法缺口：让 Agent 根据 verifier state、检索置信度、历史收益和剩余预算进行 **检索路由与 abstention**，而不是无条件检索更多内容。

### 2.3 “再做一个多 Agent 系统”已经缺少新颖性

A Minimal Agent、Numina、OpenProver、LeanMarathon、APOLLO、Mechanic、M2F 和 SorryDB 等工作已经覆盖了 iterative feedback、search、memory、planner-worker-verifier、并行协作、项目级 CI 与修复流程。宽泛的“加入 memory”“加入 reviewer”“加入多个角色”已经不足以成为论文主张。

然而，现有系统通常同时改变基础模型、上下文长度、token、编译次数、工具接口和 wall-clock，很难知道性能提升究竟来自哪一个组件。这使得 **matched-budget 的组件因果归因** 仍然是一个相对清楚的缺口。

### 2.4 真实仓库任务和竞赛题不是同一分布

SorryDB、VeriSoftBench 和 MathlibPR 表明，真实任务中的 API、局部定义、版本、依赖深度和项目约定会系统性改变结果。一个在 isolated theorem 上表现良好的方法，未必能在 repository hole repair 中保持优势；build passing 也不等于 merge readiness。

这意味着主实验至少要包含两个任务层：

1. statement-level autoformalization，用于研究表示和语义；
2. repository-level one-hole repair，用于研究检索、反馈和成本。

PR 治理或大项目协作可作为外部有效性测试，但不应在第一阶段被设为第三个同等规模的主战场。

### 2.5 若干原始 idea 应被降级或停止

审计后，以下宽泛主张不再适合作为独立项目：

- 泛化的 compiler-guided local repair；
- 一个独立的 LeanSpec semantic critic；
- 一般性的 verified memory；
- 宽泛的 repository coherence Agent；
- 仅凭角色分工定义的新 multi-agent architecture。

它们仍可作为实验因子、baseline 或后续细分问题，但不应占据当前论文的核心 novelty。

---

## 3. 修订后的核心研究问题

### 3.1 主问题

本项目的主问题可以写成：

> **在相同基础模型、相同任务样本和显式资源约束下，Lean Agent 的不同组件对形式有效性、语义忠实性、证明/修复成功率以及成本分别产生多大的边际效应？这些效应是否随任务类型、依赖复杂度和错误类别发生变化？**

这比“哪个系统分数最高”更具体，因为它要求回答：

- 某个组件帮助了哪些 item，而不是只看平均值；
- 它是否只是使用了更多调用；
- 它是否出现负迁移；
- 它是否把一种失败转移成另一种失败；
- 它与其他组件是否存在交互。

### 3.2 任务与组件应当分层，而不是强行做一个巨大系统

不同组件并不适用于所有任务。更合理的分层如下：

| 任务层 | 首要实验因子 | 次要实验因子 |
|---|---|---|
| statement autoformalization | representation、compiler feedback、semantic reviewer | retrieval、candidate reranking |
| repository hole repair | compiler feedback、retrieval routing、stopping | memory、reviewer、parallel search |
| project/PR stress test | version handling、regression checks | persistent memory、coordination |

因此，AgentEvalLean 不应直接运行一个包含六个二元因子的完整 `2^6` 全因子实验。那会产生 64 个条件，成本高、统计功效低，而且许多条件没有明确语义。修订后的设计应分三步：

1. **单因素筛选：** 在 matched budget 下逐一比较 feedback、representation、retrieval 和 reviewer；
2. **部分因子或分层交互实验：** 只对通过 pilot 的组件研究两两交互，例如 `feedback × retrieval` 或 `representation × reviewer`；
3. **跨任务复现：** 将最稳定的结论放到第二个任务层验证，而不是把所有组件都塞进每个任务。

### 3.3 论文需要的不只是协议，还需要实证发现

“我们控制了预算”本身不足以支撑一篇强 ICLR 论文。最终工作至少应产生以下三类结果中的两类：

- 一个在两个数据切片或两个任务层都稳定成立的正向组件效应；
- 一个清楚的负结果或反直觉交互，例如 retrieval 只在高依赖任务有效、reviewer 在相同预算下反而降低成功率；
- 一种现有 pass-rate 排名无法揭示、但语义或成本分析能够揭示的结论反转。

换言之，protocol 是必要条件，**可泛化的经验规律** 才是论文的中心。

---

## 4. 评测框架需要先被定义清楚

### 4.1 不再使用未定义的缩写代替语义

现有材料频繁使用 TS/SO/TO/BF 四格，但不同段落对 TO 与 SO 的自然语言解释存在潜在歧义。正式实验前应以代码和标注协议为准，冻结唯一映射。为避免在说明阶段继续混淆，本文使用更直观的记法：

| 记法 | 含义 |
|---|---|
| **V+F** | Lean 有效，并且忠实表达原意 |
| **V−F** | Lean 有效，但语义漂移或弱化 |
| **¬V+F** | 未通过 Lean 检查，但从结构和人工判断看仍保留原意，属于可修复的编译边界失败 |
| **¬V−F** | 既未通过 Lean 检查，也未保留原意 |
| **UNKNOWN** | 现有 oracle、probe 或专家无法可靠判断 |

在最终代码中可以继续保留 TS/SO/TO/BF 字段，但必须在 `GLOSSARY_AND_METRICS.md` 中给出明确映射，并用单元测试验证聚合脚本没有交换类别。

### 4.2 资源预算不能只写“相同成本”

Agent 实验的资源不是一个标量。建议将每个条件的预算定义为资源向量：

```text
B = (model calls, generated tokens, compiler calls,
     retrieval calls, wall-clock time, monetary cost)
```

主比较应优先匹配：基础模型、model-call 上限、generated-token 上限和 compiler-call 上限；wall-clock 与美元成本作为额外结果报告。对于 parallelism，无法同时做到“总计算量完全相同”和“wall-clock 完全相同”，因此必须分开回答两个问题：

- 在相同总 token/tool budget 下，并行是否提高成功率或仅降低延迟？
- 在相同 wall-clock 下，并行是否值得额外计算成本？

同理，reviewer 和 critic 不是免费的。加入 reviewer 时，应从同一总调用预算中扣除它的调用，而不是给实验组额外模型调用后再声称架构更好。

### 4.3 每条 trajectory 必须可重放

每个 item 的日志至少应包含：

- task/source/repository/commit/toolchain checksum；
- prompt、模型 endpoint、temperature、seed；
- 每次生成、检索和编译调用；
- retrieval query、候选、得分和采用结果；
- compiler/proof-state observation；
- patch、accept/revert 决策；
- memory 的读写内容及来源；
- 重复 query、无效 tool call、error loop；
- stop reason；
- token、调用、延迟和成本；
- 最终 V/F 标签、proof result 和 repository regression result。

只有这样，后续才能判断一个 Agent 是因为规划更好而成功，还是因为多试了十次。

### 4.4 Pilot 门槛与论文统计结论必须分开

目前的 100-item retrieval pilot 以 5pp 提升作为 Go 条件，这适合作为筛选信号，但不足以单独支持最终 superiority claim：5pp 在 100 个 paired item 上只相当于约 5 个任务，结果很容易受样本组成和随机性影响。

因此应明确两阶段标准：

- **Pilot 阶段：** 用预设效应阈值判断是否值得扩展；重点看 effect direction、成本前沿和失败类型；
- **Confirmatory 阶段：** 扩大任务数或做多个独立重复，报告 paired confidence interval、McNemar 或 paired bootstrap、effect size 和 success-set overlap。

负结果同样需要置信区间，不能因为“没有显著提升”就直接写成“组件无效”。

---

## 5. 候选方向的重新归类

| 角色    | 方向                  | 当前决定                | 说明                                                            |
| ----- | ------------------- | ------------------- | ------------------------------------------------------------- |
| 主论文   | **AgentEvalLean**   | GO                  | 研究 matched-resource 下的组件效应与交互；不能包装成新 Agent topology           |
| 方法候选  | **Sketch2Lean-IR**  | 条件 GO               | 只有在提高 V+F 或降低成本、且不增加 V−F 时才独立成文                               |
| 方法候选  | **AdaRetrieve**     | 条件 GO               | 重点是 verifier-aware routing、abstain 和 stop，而非再训练一个静态 retriever |
| 测量基础  | **DynAlignBench**   | 条件重构                | 先作为语义评测与任务 manifest；出现可靠排名反转后再考虑独立发布                          |
| 后续候选  | **ProvableForm**    | 暂缓                  | 需要先有可靠 faithfulness gate 和等价候选集合                              |
| 实验因子  | **PatchMem**        | Reserve             | 仅保留跨任务、跨版本、可拒绝的 verified replay；注意测试泄漏                        |
| 后续候选  | **LemmaMiner**      | Reserve             | 需先观察稳定重复失败簇和可复用 lemma 的客观 endpoint                            |
| 非独立项目 | **BoundaryPatch**   | Stop as standalone  | 作为表示/编辑方式 ablation 保留                                         |
| 非独立项目 | **LeanSpec-Critic** | Stop as standalone  | LeanSpec 只作为低成本 prefilter/routing feature，不作为语义证书             |
| 非独立项目 | **RepoCoherence**   | Stop as broad claim | 只保留具体版本迁移或回归修复切片                                              |

这个归类的意义是减少同时推进的主张。当前只有一个确定的主论文问题；其他方向必须通过 pilot 才能升级。

---

## 6. 三个 pilot：顺序、内容和决策门槛

现有材料把三个实验编号为 P01、P02、P03，但这些编号与十个候选项目的编号重叠，容易造成误解。后续建议在汇报和代码中使用描述性名称，或改称 Pilot A/B/C。更重要的是，语义测量必须先于表示实验完成校准，否则无法判断表示方法是否只是提高了编译率。

### Pilot A：语义测量与标注校准（原 P03 的前置部分）

**目标。** 建立能够支持后续实验的 V/F 四格、UNKNOWN 和裁决协议，确认 compiler、AST/BEq+ probe、LLM judge 与 Lean 专家之间的关系。

**数据。** 从 Lean-GAP v7 选取与后续主测试集按 source group 隔离的 calibration subset。先做 20 项协议校准，再做至少 40 项双盲标注。

**需要比较。**

- compile/typecheck 结果；
- canonical AST 或 BEq+ 等可机械 probe；
- 一个固定、版本记录完整的 LLM judge；
- 两位 Lean 专家的独立标签与裁决结果。

**Go 条件。** 标注指南稳定后，盲测集 exact agreement 达到约 .80，且 Cohen's κ 至少达到 .65；UNKNOWN 的触发条件清楚，judge disagreement 能被显式保留。若 κ 低于 .50，或专家无法稳定区分“语义漂移”和“仅编译失败”，则先返工协议，不进入系统优越性比较。

**主要产物。** `ANNOTATION_GUIDE.md`、带 source hash 的 calibration manifest、双盲标签、裁决日志、metric glossary 和聚合脚本单元测试。

### Pilot B：表示是否改变编译边界（原 P01）

**研究问题。** typed sketch、受限 JSON IR 或 grammar constraint 是否比 raw Lean generation 更容易得到 V+F，而不是仅把错误转化为 V−F？

**数据与环境。** Lean-GAP v7；固定 Lean `v4.29.1` 和 Mathlib `5e932f9`；与 Pilot A 的 calibration items 完全隔离。建议先做 20 项 dry run，再扩展到约 200 项。

**条件。**

1. raw Lean text；
2. grammar-constrained Lean text；
3. SAF-style typed JSON IR + deterministic translator；
4. typed-hole/metavariable sketch + deterministic elaboration/filling。

四组必须使用同一基础模型、相同 seed 集、相同 generated-token 和 compiler-call 上限。translator 自身失败要单独计数，不能被隐藏在“模型失败”中；translator 的人工开发成本也应在局限性中说明。

**主指标。** V+F rate。次指标包括 V−F、¬V+F、¬V−F、compiler calls、time-to-valid、edit/retry 次数和 failure transition。

**Go 条件。** 相对 raw 条件，V+F 至少提高 8pp；或在 V+F 非劣、忠实性下降不超过 2pp 时，compiler calls 至少减少 20%。若 V+F 增益低于 3pp、没有成本收益，或 V−F 增加超过 2pp，则停止继续扩展更复杂的 IR。

**解释要求。** 必须区分收益来自 grammar constraint、结构化字段、类型信息还是更多 deterministic code；否则不能把全部增益归因于 “typed representation”。

### Pilot C：自适应检索与真实 hole repair（原 P02）

**研究问题。** 在真实 repository hole 上，Agent 能否根据 proof state、错误类型、检索收益和剩余预算，在 no retrieval、local premise、global group、graph expansion 之间进行有用的路由，并在不需要检索时 abstain？

**数据与环境。** SorryDB-2601 的版本固定任务。工程风险较高，因此按 5 → 20 → 100 个任务分阶段扩展：

1. 5-item smoke test：验证下载、构建、单 hole verifier 和日志；
2. 20-item stratified pre-pilot：覆盖不同 repository、Lean 版本和依赖深度；
3. 100-item pilot：仅在前两阶段环境成功率和运行时间可接受时启动。

**初始条件。**

- cheap deterministic tactics/automation；
- single-agent iterative feedback，无 retrieval；
- 固定 local retrieval；
- adaptive router，可选择 abstain/stop。

global group、graph retrieval 和 verified memory 应在基础 harness 稳定后加入，避免第一轮同时引入过多变量。LeanSpec 可作为 router feature 或 reranker，但必须与 BM25、通用 dense retriever 或其他公开 baseline 比较，不能把已有 checkpoint 当作默认优势。

**验证标准。** 修改后的文件编译；只消除目标 `sorry`；其他 hole、声明和测试不被意外修改；保存 exact diff 和 regression log。

**Go 条件。** 在相同总资源下 exact one-hole pass 估计提高至少 5pp，或在 pass 不降低时 compiler calls 减少至少 25%；同时不能出现明显的跨版本负迁移。该门槛只用于决定是否扩大实验，最终论文仍需更多任务或独立重复。

**额外约束。** 第一轮不要启用 persistent memory，以免 retrieval policy 与 memory reuse 混淆。跨任务 memory 若后续加入，必须按时间顺序评测，禁止读取未来测试任务产生的 patch。

---

## 7. Pilot 之后如何形成 AgentEvalLean 主实验

三个 pilot 不是三篇论文，而是主实验的因子筛选与测量准备。建议采用以下决策流程：

```text
Pilot A：语义测量是否可靠？
  |-- 否 -> 修订标签与 oracle；暂停任何“语义提升”主张
  `-- 是 -> 进入表示和 reviewer 实验

Pilot B：表示是否提高 V+F 或显著降低成本？
  |-- 是 -> representation 成为主实验因子，并可能形成独立方法线
  `-- 否 -> 仅保留 raw/grammar baseline，不继续扩展 IR

Pilot C：adaptive retrieval 是否改善成本-成功率前沿？
  |-- 是 -> retrieval routing 成为主实验因子，并可能形成独立方法线
  `-- 否 -> 使用最强固定 retrieval 作为 baseline，不再主张 router novelty
```

通过筛选后，AgentEvalLean 只研究保留下来的组件。一个可行的确认性设计是：

### Statement 层

- single-shot raw baseline；
- iterative compiler feedback；
- `+representation`（仅当 Pilot B 通过）；
- `+semantic reviewer`；
- 必要的 `representation × reviewer` 交互。

### Repository hole 层

- cheap automation；
- iterative compiler feedback；
- fixed retrieval；
- `+adaptive retrieval`（仅当 Pilot C 通过）；
- `+memory` 或 `+parallelism` 中至多再选一个，并单独匹配预算。

这样每个任务层只需 4–8 个有意义的条件，而不是 64 个难以解释的组合。

主论文的最低成功条件不应是“某个复杂 Agent 总分最高”，而应是：

1. 至少一个组件效应在预先声明的任务切片上稳定成立；
2. 至少一个负迁移或交互被可靠测量；
3. 结论在 matched-resource 下仍成立；
4. 语义评测没有被 compile-only 指标替代；
5. 10% 独立重跑能够复现主要效应方向和预设区间。

---

## 8. 本轮分析新增的关键风险

### 8.1 “评测论文”可能被认为缺少方法贡献

AgentEvalLean 的风险不是没有工作量，而是 reviewer 可能把它看成 benchmark engineering 或 ablation collection。缓解方式是：

- 把 causal estimand、resource matching 和 task stratification 写成清楚的方法框架；
- 产生可迁移的经验规律，而不是只给一张大表；
- 提供能被其他 Lean Agent 直接接入的 harness 和 trajectory schema；
- 预先声明哪些负结果也构成结论。

### 8.2 Pilot A 与 Pilot B 原先存在依赖倒置

表示实验的 Go 条件依赖语义标签，但原路线把完整 benchmark/semantic pilot 放在表示实验之后。修订后应先完成标注协议和小规模 calibration，再解释表示结果。两者可共享数据管线，但 calibration items 与最终 test items 必须隔离。

### 8.3 全因子设计会超出时间和统计能力

feedback、retrieval、memory、reviewer、representation、parallelism 六个因子构成 64 个条件；若每个条件再跑多个 seed 和 100–200 个任务，九月底前难以完成可靠实验。应使用分阶段筛选和 fractional/hierarchical design，只研究有理论意义的交互。

### 8.4 Persistent memory 容易造成隐性测试泄漏

如果 Agent 在处理测试任务时把成功 patch 写入 memory，并让后续测试 item 读取，结果会依赖任务顺序，也可能形成跨 item 泄漏。memory 实验必须采用 chronological protocol、固定顺序、source/target version metadata 和“仅使用过去信息”的约束，并报告顺序敏感性。

### 8.5 LeanSpec 与 benchmark 可能存在训练重叠

LeanSpec 的检索资产来自 Mathlib 和相关数学语料。任何在 Lean-GAP、SorryDB 或 Mathlib 派生数据上的实验都需要检查 theorem/source overlap、近重复和时间边界。至少应报告：retriever 训练语料版本、index commit、benchmark source、近重复检测方法，以及排除重叠后的结果。

### 8.6 模型 endpoint 与成本账本必须可追溯

当前合同中出现了具体模型标识，但 API endpoint、版本和可用性需要在正式运行时重新固定。每次请求应保存 provider metadata；若中途更换模型，所有可比条件必须同步重跑或明确分为不同实验批次。

### 8.7 100 个任务上的 5pp 不能被写成最终结论

该阈值适合筛选，但统计功效可能不足。确认性实验需要扩大任务数、增加独立重复，或把主要结论写成成本前沿和 paired item effect，而不是只看一个 5pp 点估计。

---

## 9. 后续执行计划

以下时间表是内部研究计划，不代表任何会议官方日期。

| 时间 | 主要工作 | 必须产物 | 决策门槛 |
|---|---|---|---|
| **7 月 16–18 日** | 冻结术语、资源预算、数据与版本 | `GLOSSARY_AND_METRICS.md`、`RESOURCE_BUDGET.yaml`、source/checksum manifest | TS/SO/TO/BF 映射无歧义；模型和环境可重建 |
| **7 月 19–21 日** | Pilot A 标注校准；三个任务各做 5-item smoke test | annotation guide、20-item calibration、trajectory schema、dry-run report | 环境可运行；专家协议达到可接受一致性 |
| **7 月 22–26 日** | Pilot B 先跑 20 项，再决定是否扩到约 200 项 | representation comparison、failure transition、成本表 | 达到 Go 门槛或明确 no-go |
| **7 月 22–29 日** | 与 Pilot B 并行完成 SorryDB 20-item 环境 preflight | 20 个可重建环境、exact one-hole verifier、index hash | 环境成功率和运行时间足以扩展 |
| **7 月 30 日–8 月 5 日** | Pilot C 扩展到 100 项；完成固定与自适应检索对照 | cost-success frontier、paired item log、routing regret | 达到 Go 门槛或降级为固定 retrieval baseline |
| **8 月 6–9 日** | 项目决策会：选择主实验因子和可选第二条方法线 | 决策日志、冻结后的 confirmatory protocol | 最多保留一个独立方法项目 |
| **8 月 10–20 日** | 运行分层 matched-budget 主实验 | statement/hole 两层结果、交互分析、完整 raw logs | 至少形成一个稳健效应和一个失败/交互结论 |
| **8 月 21–28 日** | 鲁棒性、污染、版本与 10% 独立重跑 | contamination audit、cross-version slice、rerun report | 主要效应方向可复现 |
| **8 月 29 日–9 月 5 日** | 结果冻结、自动生成图表和表格 | frozen tables、figure scripts、artifact manifest | 不再修改 test split 或主要指标 |
| **9 月 6–12 日** | 完整论文初稿 | 主论文全文、附录和 reproducibility statement | 所有主张可映射到 raw artifact |
| **9 月 13–20 日** | 内部审稿与有针对性的补实验 | reviewer-response matrix、最终消融 | 只补能改变核心结论的实验 |
| **9 月 21 日以后** | 投稿缓冲与最终整理 | anonymized release package | 论文边界不再扩张 |

### 接下来最先交给 Codex 的任务

1. 新建并冻结 `GLOSSARY_AND_METRICS.md`，明确 V/F 四格与仓库现有 TS/SO/TO/BF 的一一映射；
2. 新建 `RESOURCE_BUDGET.yaml`，规定每个条件的 model calls、tokens、compiler calls、retrieval calls 和 wall-clock 记录方式；
3. 为 Lean-GAP 和 SorryDB 生成内容寻址的 `TASK_MANIFEST.jsonl`，包含 source、license、revision、toolchain 和 checksum；
4. 实现最小 single-shot 与 single-agent iterative baseline，并统一 trajectory JSONL schema；
5. 完成 Pilot A 的 20-item calibration 和三个方向的 5-item dry run；
6. 只有当上述产物通过校验后，才启动 20-item 或 100-item 扩展。

---

## 10. 论文包装策略

### 10.1 主论文：AgentEvalLean

最稳妥的主论文定位是：

> **A matched-resource causal study of Lean agents across statement autoformalization and repository proof repair.**

核心贡献应包括：

- 统一且可重放的 state/action/resource/semantic schema；
- 经过预注册式冻结的分层干预协议；
- 组件边际效应、成本前沿、success-set overlap 和 failure transition；
- 至少一个负结果或任务依赖的交互；
- 开放的 manifest、harness、trajectory 和分析脚本。

论文不应声称发明了第一种 Lean Agent、第一种 memory 或第一种多 Agent 架构，也不应仅凭 pass rate 证明语义改进。

### 10.2 可选第二篇：只在一个方法 pilot 明确胜出时保留

- 若 Pilot B 明确通过，可围绕 **representation at the compile boundary** 写独立工作，主张 typed representation 改变了何种 failure transition，并给出语义非劣与成本收益；
- 若 Pilot C 明确通过，可围绕 **verifier-aware adaptive retrieval** 写独立工作，主张不同检索粒度、abstain 和 stopping policy 改善了成本-成功率前沿；
- 二者只能优先选择一个。不能把同一批数据、同一张 ablation 表或同一主效应拆成两篇论文。

### 10.3 Benchmark 的位置

DynAlignBench 首先应是 AgentEvalLean 的评测 artifact。只有同时满足以下条件时，才考虑独立论文：

- source、license、revision 和环境可公开；
- 专家标签可靠，UNKNOWN policy 清楚；
- 不同系统的排名或结论在 semantic/cost contract 下发生稳定变化；
- benchmark 不只是把已有数据重新拼接；
- 有长期维护或动态更新方案。

---

## 11. 当前可以说什么，不能说什么

### 现在可以说

- 已审计文献中，Lean Agent 系统的组件比较普遍存在模型、预算、工具和上下文混杂；
- compile/type/proof/faithfulness/repository quality 是不同评测层级；
- retrieval 在不同任务和依赖结构上可能正向、无效或负迁移；
- 泛化 local repair、独立 semantic critic 和一般性 multi-agent topology 已经相当拥挤；
- 当前最清楚的研究机会是 matched-resource 组件归因，以及 typed representation 或 adaptive retrieval 的受控研究。

### 现在不能说

- 不能说新的 pilot 已经提升了任何指标；
- 不能说 LeanSpec 能判断 theorem equivalence 或语义忠实性；
- 不能说多 Agent 一定优于单 Agent；
- 不能说完整 benchmark 已经发布或能够重建；
- 不能说三个 pilot 都会发展成论文；
- 不能把内部 Go 阈值写成文献结论或统计显著性结论。

这一区分也应直接体现在暑校汇报中：当前阶段展示的是 **经过核验的研究判断与实验设计**，而不是尚未运行的 preliminary result。

---

## 12. 最终判断

经过本轮分析，项目主线应继续保留，但需要从“大而全的 Agent 因子实验”收缩为一个分阶段的研究计划：

1. 先解决语义测量是否可靠；
2. 再分别筛选表示和检索是否有真实主效应；
3. 只把通过筛选的组件放入 matched-resource 主实验；
4. 用跨任务、成本和失败类型分析形成论文结论；
5. 只在某一方法线出现独立、稳定效应时考虑第二篇论文。

这一路线仍然能够实践 Agent 的核心问题——state、action、tool use、feedback、memory、planning、stopping 和 credit assignment——但不会把学习 Agent 等同于堆叠角色。最终要回答的始终是同一个问题：

> **在 Lean 的可验证环境中，究竟是哪一种能力在帮助系统，帮助发生在哪个层级，代价是多少，以及这种帮助是否仍然忠实于原始数学目标。**

---

## 资料与证据入口

本说明综合并重构了以下现有材料：

- `DEEP_RESEARCH_VALIDATION.md`：Deep Research 结论与代码/数据事实的核验边界；
- `SUMMER_SCHOOL_REPORT.md`：当前研究图景、候选方向排序与三个 pilot 的状态；
- `ICLR_ROADMAP.md`：原始八周路线、baseline、ablation 和结果冻结条件；
- `SUMMER_SCHOOL_DECK_OUTLINE.md`：暑校汇报的 15–20 分钟叙事；
- `RESEARCH_PROGRAM_EXPLANATION.md`：十个 idea、文献碰撞和原始执行逻辑。

论文级事实仍应回到仓库中的 `evidence_registry.jsonl`、`claim_source_map.csv`、各论文 `analysis.md` 与固定 revision 的 `metadata.json`/`reproduction.md` 核验。本文新增的实验顺序、门槛和风险判断属于研究计划与跨材料综合，不应被误写成既有论文结论。
