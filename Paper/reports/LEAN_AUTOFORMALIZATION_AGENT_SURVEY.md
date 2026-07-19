# Lean Autoformalization Agent：系统版图、公共模块与受控评测路线

> 版本：2026-07-17  
> 范围：theorem statement autoformalization 为主，proof agent 与 project agent 为对照。  
> 实验状态：**NO REAL MODEL CALLS · NO EMPIRICAL CLAIMS**。

## 个人评价

- **研究机会：** 当前最有价值的问题不是再画一张多角色 Agent 图，而是把 compiler
  feedback、representation、retrieval、reviewer 和 memory 放进同一预算合同，测清每个
  组件改变了哪些任务、错误和成本。
- **最可靠的已有结论：** Lean 反馈能修复相当一部分形式错误，但不会报告“命题虽然合法却
  已经换了意思”。语义审核又远未达到 kernel 那样的确定性。
- **主要技术风险：** 不同论文使用的模型、Lean/Mathlib 版本、题集、token 上限、并行度和
  reviewer 不同。系统分数更高，不能自动归因于 Agent 架构。
- **当前切入点：** 先做 statement-level one-shot 与 compiler-feedback retry，保留逐轮
  trajectory，再根据失败分布决定是否投入 typed IR、retrieval 或 semantic reviewer。

---

## 摘要

Lean 为自然语言数学自动形式化提供了多层机械检查：parser 处理语法，elaborator 解析名称、
隐式参数和类型类，type checker 检查项的类型，kernel 接受最终项。Agent 可以把这些错误当作
观测，修改候选后再次检查。问题在于，Lean 只能判断表达式是否合法，不能直接判断它是否忠实
表达原命题。

本报告复核八篇主线工作：Process-Driven Autoformalization、FormalAlign、Signal-Coverage /
SAF、FormalRx、A Minimal Agent、Mechanic、Numina-Lean-Agent 和 OpenProver；APOLLO 与
LeanMarathon 作为长程系统侧栏。前四篇主要研究数据、评价和语义诊断，后四篇展示不同程度的
在线证明 Agent。它们共同暴露出一套可以抽取的公共模块：`ModelClient`、`LeanRunner`、
`DiagnosticParser`、`RepairPolicy`、`Retrieval`、`SemanticReviewer`、`TrajectoryStore`、
`BudgetManager` 和 `Evaluator`。

报告最后给出受控评测协议：先以 10–20 条 statement task 比较 one-shot 与最多三轮 compiler
feedback；同时报告 validity、faithfulness、调用成本和状态转移，不把 compile pass rate 当作
唯一指标。本仓库已经实现 12 条离线 fixture、真实 Lean 编译、完整 trajectory 和四个 Demo，
但尚未执行真实模型实验。

## 1. 任务边界

### 1.1 四类相邻任务

| 层级 | 输入 | 输出 | 语义风险 |
| --- | --- | --- | --- |
| Statement autoformalization | 自然语言命题 | Lean theorem signature | 最高：形式目标本身由系统决定 |
| Proof autoformalization | 命题与自然语言证明 | Lean statement + proof | 同时有陈述漂移与证明失败 |
| Automated theorem proving | 固定 Lean statement | Lean proof | statement 已固定，主要检查证明 |
| Project formalization | 论文、教材、仓库 | 多文件 Lean 项目 | 还要处理依赖、API、CI 与维护 |

A Minimal Agent、Mechanic、APOLLO 和 OpenProver 的主要实验属于 ATP；Numina 和 LeanMarathon
扩展到项目级。它们适合提供 compiler loop、memory、retrieval 和 orchestration 组件，却不能
直接证明 NL-to-Lean statement 是忠实的。

### 1.2 七层检查不能合并成一个 compile rate

![从语法到仓库稳定性的七层检查](../figures-tables/evaluation-layers.png)

1. **Parse：** token 能否构成 Lean syntax。
2. **Elaborate：** identifier、namespace、implicit argument、coercion、typeclass 能否解析。
3. **Typecheck：** elaborated term 是否具有声明的类型。
4. **Kernel：** 最终项是否被可信内核接受。
5. **Faithfulness：** Lean 命题是否保留自然语言中的对象、量词、假设和结论。
6. **Proofability：** 固定 prover 在预算内能否证明这个命题。
7. **Repository：** 放回真实项目后 import、API、namespace 和 CI 是否稳定。

前四层主要由 Lean 给出硬信号；第五层通常依赖人工、LLM judge、表示相似度或双向证明等不完备
信号；第六、七层还依赖 prover 和仓库环境。任何系统若只报“编译通过”，都没有覆盖后面三层。

## 2. 评价与语义主线

### 2.1 Process-Driven Autoformalization：把首次错误变成过程标签

[完整 capsule](../../Context/research/literature/paper-capsules/P0009/analysis.md)

![PDA：自然语言、形式语言、编译反馈和过程监督](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0009-process-driven-autoformalization/figure-1-pda-overview.png)

PDA 不是在线 repair agent。系统先构造 FormL4：每条数据同时保存自然语言 statement、自然
语言 proof、Lean statement、Lean proof 和 theorem environment。生成结果交给 Lean 后，
Process-Supervised Verifier 根据 first error location，把错误之前的步骤视为正确、之后视为错误；
Outcome-Supervised Verifier 只广播最终 compile/fail。verifier 再用于筛选训练记录。

核心价值在于把一个二元结果细化成“从哪一步开始失效”。主表中，baseline SFT 在三个 split 的
compile rate 为 21.89/28.76/23.72，RFT+VEA 为 27.43/35.67/26.87。但 60 条人评中，Real
split 的语义得分只有 0.30，且 enhanced 与 baseline 的 0.80 对 0.78 没有显著差异。这说明
proof compilation 是有用 proxy，却不是 faithfulness certificate。

可复用部分：first-error labeling、statement/proof/environment schema、RFT 与 verifier-filtering
基线。不能复用为结论的部分：把 compile gain 直接表述为语义提升。

### 2.2 FormalAlign：把 NL/Lean 对齐作为独立预测任务

[完整 capsule](../../Context/research/literature/paper-capsules/P0010/analysis.md)

![FormalAlign 的生成损失与对比对齐损失](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0010-formalalign/figure-2-p003.png)

FormalAlign 同样不是 Agent。它用 Mistral-7B 同时优化 autoformalization cross-entropy 与 NL/Lean
contrastive loss；推理时平均 token certainty 与 representation similarity，输出 alignment score。
负例通过删 premise、删 variable、换 type/operator/number 和排列结构合成。

它把“Lean 接受但命题错误”明确提升为一等评测目标，这是重要贡献。但主评测主要是六类合成
扰动，80 条人评还被用于阈值搜索。miniF2F-test 上 FormalAlign 的 AS/precision/recall 为
64.61/66.70/63.37；该数字不能解释为真实分布上的 64.61% 语义正确率。训练代码、checkpoint、
环境锁和完整评测实现也没有在审计版本公开。

可复用部分：corruption operators、alignment score 作为低成本 triage。正确用法是把它放在
compiler 后、昂贵 reviewer 前；不应把 embedding score 当作语义证明。

### 2.3 Signal-Coverage / SAF：把形式有效性与语义等价交叉

[完整 capsule](../../Context/research/literature/paper-capsules/P0036/analysis.md)

![TS、SO、TO、BF 四格信号矩阵](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0036-signal-coverage/figures/figure-1-p002.png)

该工作把 candidate 放入四格：

| Cell | Lean validity | 语义等价 | 含义 |
| --- | --- | --- | --- |
| TS | 通过 | 是 | 形式和语义均成功 |
| SO | 通过 | 否 | 可编译但语义漂移 |
| TO | 失败 | 是 | 基本理解正确，但形式实现失败 |
| BF | 失败 | 否 | 两方面都失败 |

它比较 Vanilla、Lean-Retry、四样本 Sample-Filter 和 typed JSON IR 的 SAF。DeepSeek V4-Pro
在 ProofNet# 186 条上的 Vanilla `(TS,SO,TO,BF)` 为 `(95,16,61,14)`；Lean-Retry 为
`(131,10,41,4)`。更重要的是 per-item transition：Lean-Retry 修回 14/16 个原 SO，同时又
制造 8 个新 SO。只看 aggregate compile rate 看不到这种 semantic turnover。

局限同样关键：语义标签主要来自 Claude Opus 4.7 和 GTED，两者在 feedback output 上相差
26–37 个百分点；item-level artifacts 和精确 Mathlib image 未公开。SAF 在这里更像诊断 probe，
不能据此断言 typed IR 优于所有文本方法。

可复用部分：四格矩阵、4×4 transition table、judge disagreement、`UNKNOWN`、Wilson/bootstrap
区间。P00 和后续正式实验都采用这一思路，但把 `V/¬V` 与 `F/¬F` 写成更直观的标签。

### 2.4 FormalRx：从二元判断推进到类别、位置与修正

[完整 capsule](../../Context/research/literature/paper-capsules/P0041/analysis.md)

![FormalRx 输出 verdict、位置、错误类别和修正](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-formalrx-2607-04655/figure-1-p002.png)

FormalRx 用 SCI taxonomy 将错误拆成 Semantic、Constraint、Implementation 三个维度，共 28 类；
模型一次输出 verdict、category、location 和 correction。核心模型不是 Agent，Appendix H 才把
结构化诊断放入三轮 self-refinement。

FormalRx-8B 在 in-domain test 上的 verdict F1 为 0.881、category F1 为 0.709、location
accuracy 为 0.750、correction accuracy 为 0.729；OOD ConsistencyCheck 上 F1 降至 0.596，
而 GPT-5-mini 为 0.740。数据通过随机 item split 划分，未证明同一 seed 的合成变体不会跨 train
和 test。location/correction 还部分依赖 LLM judge。

这篇工作基本终止了“再做一个二元 semantic critic”作为独立贡献的空间。可复用的是 SCI JSON
接口和错误词表；真正缺失的是自然错误、source-group split、独立专家审核和 matched-budget
downstream repair。

## 3. 在线 Agent 主线

### 3.1 A Minimal Agent：先建立强而小的移动基线

[完整 capsule](../../Context/research/literature/paper-capsules/P0017/analysis.md)

![A Minimal Agent：Proposer、Reviewer、Memory 与 Tools](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0017-minimal-agent/figures/figure-1-p001.png)

工作流如下：

1. Proposer 读取固定 Lean theorem、当前候选、反馈和 memory。
2. 可选调用 LeanSearch 与 web search。
3. Lean 编译候选；若仍有 `sorry`，提取 goal state。
4. deterministic checks 和 LLM reviewer 检查额外 axiom、statement 修改与作弊。
5. 将反馈压缩进 self-managed context，进入下一轮。

它的科学贡献不是组件多，而是 bottom-up ablation：compiler feedback 增益最大，memory 次之，
search 较小。最终系统用 Claude Opus 4.5、最多 50 轮和 32k thinking budget，在 PutnamBench
报告 54.7%，平均约 1.4M tokens/problem 和 $12.6/problem。组件对照仍非严格 matched-budget：
memory 改变上下文，search 增加调用，外部 baseline 也不是同环境重跑。

可复用部分：`Proposer / Compiler / Reviewer / Memory / Tools` 五个接口、first-error taxonomy、
single-shot 与 iterative 的区分。任何新系统都应先超过这一最小基线，而不是直接与最复杂系统比。

### 3.2 Mechanic：错误块定位、Sorrify、子目标抽取与递归组装

[完整 capsule](../../Context/research/literature/paper-capsules/P0019/analysis.md)

![Mechanic 的 informal prove、formal prove、subgoal split 与递归流程](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0019-mechanic-sorrifier/figure-2-workflow.png)

Mechanic 将困难 proof 分成四步：先生成并多次审核 informal proof；再生成 Lean proof 并做最多
四轮 error repair；若仍失败，Sorrifier 根据 primary error 找到最小重叠 block，用 `sorry`
替换；最后把该位置提取成自包含 subgoal，递归证明后装回父 proof。

Sorrifier 的价值在于控制 cascading errors：每次只处理首个主要错误，改一次就重新编译。proof
tree 既是计划结构也是题内 memory。系统还调用 LeanDex/Loogle，但没有报告 query 数、top-k、
retrieval ablation 或命中率。

论文在 Putnam 2025 报告 11/12，solved problem 平均 114 分钟、$18.5、656 行和 14 个 lemma；
比较对象多数来自其他系统的报告。这个结果证明系统可完成复杂题，不足以隔离 Sorrifier、informal
verifier、retrieval 或额外预算各自贡献。

可复用部分：primary-error locality、block replacement、subgoal extraction、no-progress detection、
proof assembly。statement autoformalization 的第一阶段不需要整套递归树，但 diagnostic locality
和“无进展即停止”可以直接复用。

### 3.3 Numina-Lean-Agent：通用 coding agent 加 MCP 工具层

[完整 capsule](../../Context/research/literature/paper-capsules/P0022/analysis.md)

![Numina-Lean-MCP 的 LSP、检索、informal prover 与 discussion partner](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0022-numina-lean-agent/verified/figure-1-p002-verified-20260716.png)

Numina 不训练专用 proof policy，而让 Claude Code 控制 Numina-Lean-MCP：

- Lean-LSP-MCP 暴露 outline、goal、diagnostic、run code 与 multi-attempt。
- LeanDex/Loogle/local search 提供 Mathlib API。
- Informal Prover 生成证明思路并要求三个 verifier pass。
- Discussion Partner 提供替代路线。
- Blueprint 保存定义、中间 lemma、主定理与 dependency DAG；困难点可交给 subagent。

Putnam 2025 报告 12/12，但 A5 约 2040 分钟、3263 行、约 $1000；B6 约 797 分钟、约 $300。
这是一组强能力案例，不是组件因果实验。模型、MCP、LeanDex snapshot、prompt、compiler calls 和
token accounting 都没有完整冻结。

可复用部分：MCP 式工具边界、LSP 观测、Blueprint DAG、subagent context isolation、三次独立
informal verification。必须新增：工具路由日志、index hash、statement diff、预算计数和重复运行。

### 3.4 OpenProver：Planner、并行 Worker、blind Verifier 与持久 Repository

[完整 capsule](../../Context/research/literature/paper-capsules/P0038/analysis.md)

![OpenProver 的 Planner、Repository、Worker 和 Verifier](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0038-openprover/figure-1-openprover-loop.png)

OpenProver 把 Agent 状态公开为 Whiteboard、Repository、recent history、theorem 和 remaining
budget。Planner 可以 `spawn` Worker、读写 item、更新 whiteboard、搜索资料或提交 proof。每个
Worker 的 Verifier 不读取 Worker 的 reasoning trace；通过 Lean 的 item 才能进入 Repository。
整个 run 落盘并可 resume。

在 185 条 ProofNet、100k tokens/problem 下，Kimi K2.5 从 linear rollout 的 36.8% 提升到
57.3%，Leanstral 从 21.1% 提升到 28.1%。但 full OpenProver 同时引入 Planner、parallelism、
Verifier、Whiteboard、Repository 和 retrieval，没有逐组件 ablation；linear baseline 还允许
unlimited Lean verification。因此结果不能说明其中哪一项必要。

可复用部分：可见 state/action schema、invalid item 不入 memory、Worker/Verifier trace isolation、
resumable trajectory。当前 harness 先实现这些接口的最小子集，不在 P00 引入并行 Agent。

## 4. 两个长程系统侧栏

### 4.1 APOLLO：递归 compiler-guided proof repair

[完整 capsule](../../Context/research/literature/paper-capsules/P0032/analysis.md)

![APOLLO 的 Syntax Refiner、Sorrifier、Auto Solver 与 Proof Assembler](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0032-apollo-lean-collaboration/figure-2-apollo-framework.png)

APOLLO 串联 Syntax Refiner、Sorrifier、Auto Solver、LLM Re-Invoker 和 Proof Assembler，对失败
proof 做递归局部修复。它说明 compiler message 不必只用于全文重写，也可转成局部 subproof。
不过递归深度、top-32 sampling 和 token 预算随题变化，部分 baseline 数字来自原论文而非同环境
重跑。对本项目而言，APOLLO 是后续 local repair 的必要 baseline，不是 P00 的首要实现对象。

### 4.2 LeanMarathon：以 Blueprint、Git 与 CI 为系统记录

[完整 capsule](../../Context/research/literature/paper-capsules/P0018/analysis.md)

![LeanMarathon 的两阶段项目级工作流](../../Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0018-leanmarathon/figure-1-p003.png)

LeanMarathon 先由 Blueprinter 构造 Lean declarations、prose 和 dependency DAG，经 CI 与 Target
Reviewer 检查后进入第二阶段；多个 Worker 按 DAG leaf 工作，通过 PR 提交，CI 是唯一 merge
authority，Refiner 处理失败和接口问题。这里的 memory 不是 prompt 内聊天记录，而是 Blueprint、
Git branch、issue、PR 和可编译 repository。

三个项目 run 消耗约 245M–796M tokens，只有单次或很少重复；其 ablation 同时改变多个因素。
它的重要启示是 project-level Agent 必须 artifact-centered。statement-level 结论稳定以前，直接
复刻这套系统会把研究问题淹没在工程规模中。

## 5. 跨系统比较

### 5.1 系统真正增加了什么

| 系统 | 最核心新增信号或结构 | 没有隔离的因素 |
| --- | --- | --- |
| PDA | first-error process supervision | proof context、筛选、训练量 |
| FormalAlign | learned NL/Lean alignment score | 自然错误泛化、阈值泄漏 |
| Signal-Coverage | validity × semantics 的四格与 transition | judge 准确性、artifact 缺失 |
| FormalRx | category + location + correction | synthetic-family leakage、judge noise |
| Minimal Agent | compiler loop + managed memory | 组件间 token/call 不完全匹配 |
| Mechanic | block localization + recursive subgoals | retrieval、informal reviewer、额外预算 |
| Numina | coding agent + MCP + Blueprint | 基模、工具、预算各自贡献 |
| OpenProver | Planner/Workers/Verifier + persistent repository | 六个组件同时变化 |
| APOLLO | recursive localized repair | recursion 带来的额外 sampling |
| LeanMarathon | DAG/PR/CI 的项目 orchestration | 模型、上下文和 harness 联合变化 |

机器可读的完整矩阵位于
[`agent-module-comparison.csv`](../figures-tables/agent-module-comparison.csv)。

### 5.2 为什么不能按论文分数排序

- statement、proof、project 三种目标不同。
- fixed statement 的 proof success 不包含 NL/Lean faithfulness。
- Lean 4.17、4.19、4.24、4.26、4.27 等环境不可直接混合。
- 有的系统一次调用，有的最多 50 轮或 100k/1.4M tokens，还有的并行 Worker。
- retrieval 可来自固定 Mathlib index，也可直接 web search。
- reviewer 有 Lean kernel、LLM anti-cheating、LLM semantic judge 和人工专家等不同含义。
- pass@k、单次 Agent run 和 accumulated best 不是同一个统计量。

因此本项目只在同一 harness 中复现“组件机制”，不试图重建所有系统并比较论文主表。

## 6. 可抽取的公共 Agent 模块

![公共 Lean Agent 模块图](../figures-tables/agent-module-map.png)

### 6.1 TaskRecord

保存自然语言、允许的 imports、环境版本、gold/hidden reference、risk tags 和预算。任务 ID 与输入
内容哈希固定，避免 prompt、gold 和 reviewer label 泄漏到错误条件。

### 6.2 ModelClient

统一 `generate(task, observation) -> candidate`。模型 provider、fixture 和 replay 共享接口。真实
adapter 必须记录 model ID、prompt、raw response、usage 与 endpoint metadata；P00 只有 fixture
和 replay。

### 6.3 LeanRunner

在临时目录编译候选，保留完整 stdout/stderr、exit code、timeout 和耗时。它不只返回 boolean，
也不自行判断语义。

### 6.4 DiagnosticParser

将报错附加分类为 parser、unknown identifier/import、type mismatch、typeclass inference、unsolved
metavariable、tactic failure、timeout 等。原文永远保留，taxonomy 更新后可从轨迹重新解析。

### 6.5 RepairPolicy

根据 diagnostic 与剩余预算选择 repair、retrieve、review 或 stop。P00 只有“失败且预算允许则
repair”；后续 error-conditioned policy 才区分 syntax local edit、identifier retrieval 和 semantic
risk review。

### 6.6 Retrieval

至少区分 definition/API、premise theorem、similar formalization 和 verified repair。retrieval 是
一个可 abstain 的 action，而不是每题强制加入 top-k。每次 query、结果、index revision 和是否使用
都必须进 trajectory。

### 6.7 SemanticReviewer

输出 verdict、category、location、rationale、confidence 和 `UNKNOWN`。自动 reviewer 只是一项
辅助观测；正式 ground truth 仍由盲审与争议裁决产生。

### 6.8 TrajectoryStore 与 BudgetManager

事件类型为 `generate / compile / repair / retrieve / review / stop`。预算同时限制 generation、
compiler、retrieval、token、time；不能只统一“调用次数”。完整 raw trajectory 使解析器、统计和
viewer 能离线重放。

### 6.9 Evaluator

输出 validity、faithfulness cell、time-to-valid、time-to-valid-and-faithful、调用次数、token、成本、
failure taxonomy 和 per-item transition。aggregate table 之外必须保留 success-set overlap 和代表性
轨迹。

## 7. Lean 编译反馈应怎样进入 Agent

### 7.1 Parser error

典型信息是 unexpected token 或 expected `:`。优先做最小文本/grammar edit；检索 Mathlib 通常
没有价值。

### 7.2 Unknown identifier 或 import

可能来自拼写、namespace、缺 import 或版本变化。先检查本地 environment，再决定 definition
retrieval；不能直接让模型凭记忆不断改名。

### 7.3 Type mismatch

需要同时读取 expected/actual type、局部 binder 和 coercion。修复可能是换对象、补 coercion，
也可能暴露最初的数学对象选择错误。

### 7.4 Typeclass inference

`failed to synthesize` 不一定是库缺失，也可能是遗漏 `[Inhabited α]`、`[LinearOrder α]` 等数学
结构。自动补 instance 会改变 theorem assumptions，必须进入 semantic diff。

### 7.5 Unsolved metavariable

表示 elaborator 无法从上下文唯一决定 placeholder、implicit parameter 或 universe。typed sketch
实验应统计它是被结构化表示消除，还是被转移成更隐蔽的语义错误。

### 7.6 Tactic/proof failure

statement autoformalization 中 proof body 通常是 `sorry`，因此 tactic failure 不是主要指标；若使用
proofability probe，必须将 statement validity 与 prover ability 分开记录。

### 7.7 编译成功

编译成功只触发 semantic gate，不应自动结束为“正确”。缺假设、换变量域、弱化结论、改变量词
方向都可能完全合法。P00 的 drift Demo 专门保留这类例子。

## 8. 当前 P00：工程闭环而非模型实验

P00 含 12 条 Lean core 任务，覆盖 implication、conjunction、equality、Nat、Int、List、typeclass、
metavariable，以及三类 semantic drift。两组条件共享相同初始候选：

- `one_shot`：一次 fixture generation、一次真实 Lean compile。
- `compiler_feedback`：失败后最多三次 fixture repair，总上限四轮。

离线输出显示：one-shot 有 5/12 个 fixture candidate 可编译；feedback sequence 最终 12/12 可
编译；其中 3 个仍被 fixture 作者标为不忠实。这个数字只验证以下代码路径：错误被解析、repair
被触发、编译成功会停止、语义漂移不会被 Lean 捕获。候选是人为设计的，因此这些比例不能外推
到任何模型、题集或论文方法。

完整输出：

- `Experiment/pilots/P00-compiler-feedback-micro-pilot/runs/offline-fixture/trajectories.jsonl`
- `Experiment/pilots/P00-compiler-feedback-micro-pilot/runs/offline-fixture/item_metrics.jsonl`
- `Experiment/pilots/P00-compiler-feedback-micro-pilot/runs/offline-fixture/summary.json`
- `Experiment/pilots/P00-compiler-feedback-micro-pilot/runs/offline-fixture/failure_taxonomy.csv`

## 9. 真实 micro-pilot 协议

### 9.1 第一阶段：12–20 条 statement task

1. 冻结自然语言、gold、source group、Lean/Mathlib revision 和 checksum。
2. 同一模型、temperature、初始 prompt 和 item order。
3. A 组 one-shot：一次生成后停止。
4. B 组 compiler retry：沿用同一初始候选，最多三轮错误反馈。
5. 每条保存 candidate diff、完整报错、调用成本和 stop reason。
6. 两名 reviewer 在不看 condition 的情况下标注 faithfulness；争议项单独 adjudicate。
7. 报告 V+F、V-F、notV+F、notV-F、UNKNOWN 与 per-item transition。

该两条件比较测量的是“feedback 加额外计算”的总体效果，不足以单独归因于反馈内容。若第一阶段
出现稳定差异，第二阶段增加 matched-budget blind retry：调用次数相同，但不提供 diagnostic，
从而区分额外采样与错误信息本身。

### 9.2 主要指标

- validity：parse/elaboration/typecheck success；在固定声明模板中记录 kernel acceptance。
- faithfulness：五格标签和具体 drift 类型。
- process：calls-to-valid、calls-to-valid-and-faithful、loop、stop failure。
- cost：input/output tokens、compiler calls、wall time、monetary cost。
- stability：success-set overlap、paired transition、bootstrap interval；样本太小时不做显著性夸大。

### 9.3 失败类型

| 类别 | 观测 | 后续动作候选 |
| --- | --- | --- |
| parser | token/grammar diagnostic | local grammar edit |
| identifier/import | unknown name、namespace | environment check 或 retrieval |
| type/typeclass | expected/actual、instance | typed repair；检查假设变化 |
| metavariable | unresolved placeholder | typed sketch 或显式 binder |
| semantic drift | compile pass + reviewer reject | semantic diagnosis，禁止盲 retry |
| repeated loop | 同 hash/同 error 重复 | stop、切换策略或人工介入 |
| context overload | 错误增多、无关检索 | shrink context、abstain retrieval |
| budget exhaustion | 达到硬上限 | 失败结束，不隐藏重试 |

## 10. 分阶段研究路线

### Gate A：P00 工程验收

12 个 gold statement 可 elaboration；fixture/replay 候选序列一致；diagnostic、budget、stop reason、
raw output 和 viewer 完整。当前仓库已实现这一层，最终仍需自动化验收。

### Gate B：真实 compiler-feedback micro-pilot

只运行 one-shot、feedback retry 和必要的 blind-retry；人工审核全部 10–20 条。结果称为
preliminary observation，不作 SOTA claim。

### Gate C：Representation

只有当 parser/elaboration/placeholder 构成稳定瓶颈，才启动 P01，比较 raw Lean、grammar、typed
JSON IR 与 typed holes。必须同时观察 SO/V-F 是否增加。

### Gate D：Retrieval

只有 unknown identifier、missing API 或 premise error 达到可解释规模，才启动 P02-style local
retrieval；先比较 no retrieval 与 fixed local，再考虑 adaptive router。

### Gate E：Semantic reviewer

只有 V-F 规模足够且具备专家标签，才比较 rule check、FormalAlign、SCI/FormalRx、LLM judge、
proof-based probe。reviewer 的 false-positive repair damage 是必报指标。

### Gate F：真实仓库

statement-level 机制稳定后才进入 SorryDB 或 VeriSoftBench，加入 exact repository revision、import、
remaining sorry、API diff 和 CI gate。多 Agent 与 Blueprint 属于这一阶段，而不是暑校首跑。

## 11. 局限性

- 本报告基于 2026-07-16/17 已冻结的本地 PDF、仓库审计和 capsule；并非持续更新的系统综述。
- 部分 2026 论文只有 arXiv v1，code、dataset label 或 exact run snapshot 尚未公开。
- 论文主结果来自不同模型和环境，本报告只做机制比较，不做统一 leaderboard。
- P00 数据与候选由作者编写，只能验证工程和展示概念。
- 当前 harness 使用 Lean core；Mathlib identifier、import 和 repository failure 需要后续版本化环境。
- 自动语义审核没有完备 oracle。双向证明、LLM judge、embedding 与规则都只能提供部分证据。

## 12. 结论

现有工作已经覆盖了 compiler process supervision、alignment scoring、四格语义评测、结构化错误
诊断、最小 proof agent、递归 repair、通用 coding agent 和 planner-worker orchestration。继续增加
角色数量很难形成清楚的贡献。

仍然缺失的是一项朴素但严格的实验：同一模型、同一题目、同一环境，逐项记录 feedback 让哪些
错误从哪里移动到哪里，以及为此消耗多少计算、是否造成新的语义漂移。公共 harness 的作用不是
预设某个复杂 Agent 会赢，而是让 compiler、retrieval、reviewer 和 memory 都成为可以关闭、
计费、回放和质疑的组件。

---

## 证据索引

- [P0009 Process-Driven Autoformalization](../../Context/research/literature/paper-capsules/P0009/analysis.md)
- [P0010 FormalAlign](../../Context/research/literature/paper-capsules/P0010/analysis.md)
- [P0017 A Minimal Agent](../../Context/research/literature/paper-capsules/P0017/analysis.md)
- [P0019 Mechanic](../../Context/research/literature/paper-capsules/P0019/analysis.md)
- [P0022 Numina-Lean-Agent](../../Context/research/literature/paper-capsules/P0022/analysis.md)
- [P0036 Signal-Coverage Matrix](../../Context/research/literature/paper-capsules/P0036/analysis.md)
- [P0038 OpenProver](../../Context/research/literature/paper-capsules/P0038/analysis.md)
- [P0041 FormalRx](../../Context/research/literature/paper-capsules/P0041/analysis.md)
- [P0032 APOLLO](../../Context/research/literature/paper-capsules/P0032/analysis.md)
- [P0018 LeanMarathon](../../Context/research/literature/paper-capsules/P0018/analysis.md)
