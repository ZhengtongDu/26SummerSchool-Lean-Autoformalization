# 自动形式化管线：20 小时汇报前的状态、方案与决策建议

> 证据截点：2026-07-20。本文件按提问顺序回答；候选数据、离线 fixture 与尚未完成的远端 run 均不写成模型实验结果。
>
> 本地工作区基线为 commit `5e22c5f`，且当前有未提交的 benchmark/harness 文档与代码改动；以下“当前状态”以工作区文件和本次只读校验为准。远端运行时仅使用 `ssh -p 35249 root@10.130.136.14`。

## 1. 目前我们的数据集是什么，具体的文本在哪个文件里？

当前主线数据集是 **`NLLEAN50-v1`**：20/5/25 的 NL-to-Lean 内部评测集。文本已物化；在 50 条 reference 完成固定环境的 clean compilation 前，不启动计分模型运行。

| Track | 数量 | 模型任务映射 | 当前状态 |
| --- | ---: | --- | --- |
| `statement_theorem` | 20 | NL theorem statement -> Lean theorem signature | candidate |
| `statement_definition` | 5 | NL definition -> Lean definition | candidate |
| `proof` | 25 | NL theorem + NL proof -> Lean statement + Lean proof | candidate |

目标环境为 Lean `v4.29.1` 与 Mathlib `5e932f97dd25535344f80f9dd8da3aab83df0fe6`。基础项目的 8,249 个 build jobs 已通过；50 条 reference 的 normalized compilation 当前仍为 `0/50`。人工审批、blind review 与 license verdict 已从门禁中移除：唯一正确性门禁是 50/50 `kernel_accepted` 且 artifact 无 `sorry`、`admit`、`axiom`、`unsafe`。因此当前适合报告数据合同与评测设计，不报告模型效果。

### 文本与数据文件的准确位置

`NLLEAN50` 现有 source locator、provenance、风险字段，并已从 pinned sources 物化 50 条内部文本摘录。其具体字段与可见性边界如下。

| 目的 | 文件 | 实际内容 | 是否可当作模型输入 |
| --- | --- | --- | --- |
| 50 条候选清单 | [`Experiment/benchmarks/NLLEAN50/selection/candidates.jsonl`](../../Experiment/benchmarks/NLLEAN50/selection/candidates.jsonl) | `sample_id`、track、source revision/URL、locator、reference locator、风险 | **否**；只保存候选与出处 |
| 50 条内部文本 | [`Experiment/benchmarks/NLLEAN50/selection/nl_text_candidates.jsonl`](../../Experiment/benchmarks/NLLEAN50/selection/nl_text_candidates.jsonl) | `nl_statement`/`nl_proof` 摘录、source locator、抽取状态、摘录 hash | **尚非 public**；作为 compilation 前内部工作数据 |
| 后续 model-visible 数据面 | [`Experiment/benchmarks/NLLEAN50/public/`](../../Experiment/benchmarks/NLLEAN50/public/README.md) | 50/50 compilation 后生成的 `PromptTask` 与必要 Lean context | 当前为空 |
| 后续 evaluator-only gold | [`Experiment/benchmarks/NLLEAN50/gold/`](../../Experiment/benchmarks/NLLEAN50/gold/README.md) | normalize、kernel-accepted 的 reference | 当前为空 |
| 真实可演示文本 | [`Experiment/pilots/P00-compiler-feedback-micro-pilot/data/tasks.jsonl`](../../Experiment/pilots/P00-compiler-feedback-micro-pilot/data/tasks.jsonl) | 12 条原创 fixture 的 `natural_language`、`gold_statement`、imports | 可作**离线工程演示**，不能代表 NLLEAN50 |
| P00 候选序列 | [`Experiment/pilots/P00-compiler-feedback-micro-pilot/fixtures/responses.jsonl`](../../Experiment/pilots/P00-compiler-feedback-micro-pilot/fixtures/responses.jsonl) | 写定的错误/修复候选和 fixture faithfulness 标签 | 仅能 replay，不是模型输出 |

`NLLEAN50` 使用本地静态目录 [`Experiment/benchmarks/NLLEAN50/site/index.html`](../../Experiment/benchmarks/NLLEAN50/site/index.html)，不再使用 GitHub Pages。它只展示候选与编译准备状态；`STATUS.md` 和数据合同仍是运行状态的 source of truth。

**汇报建议：** 主数据集应称为“20/5/25、文本已物化、以 Lean v4.29.1 50/50 clean compilation 为唯一运行门禁”。现场可展示 P00 的“输入—候选—Lean 报错—修复”离线链，但须标注为非 NLLEAN50 模型实验。

## 2. 都调研了哪些工作，哪些工作已经在服务器上有搭建；若还没有搭建，哪些工作很好落地？

原 21 篇主阅读已压缩为仅与 **自动形式化 Agent** 直接相关的工作；检索、一般 Lean 工具和无关长程系统不单列为本次汇报内容。它们分为三类：语义/评价合同、固定命题上的 verifier-guided repair，以及 statement/proof/project 级编排。

| 方向 | 聚焦工作 | 对本项目的直接价值 |
| --- | --- | --- |
| statement 与语义评价 | Process-Driven Autoformalization (PDA, P0009)、FormalAlign (P0010)、Signal-Coverage / SAF (P0036)、FormalRx (P0041)、Lean-GAP (P0028) | 把 compile、faithfulness 与 proofability 分开；提供 first-error、四格、`UNKNOWN` 与结构化语义诊断 |
| verifier-guided repair | A Minimal Agent (P0017)、Mechanic (P0019)、APOLLO (P0032)、OpenProver (P0038) | compiler loop、局部修复、预算、verified-only memory 与可恢复 trajectory |
| 自动形式化与长程编排 | Numina-Lean-Agent (P0022)、M2F (P0033)、LeanMarathon (P0018) | MCP/LSP tool 边界、planning/execution/repair、Blueprint/CI 与项目级 artifact memory |

固定 Lean theorem 的 proof agent 可以借鉴模块，但**不能**直接证明 NL-to-Lean statement 的忠实性：statement 已被固定时，编译/证明成功不涵盖“自然语言有没有被悄悄改义”。论文 headline 分数也不可排序，因为模型、Lean/Mathlib、题集、token、调用次数、并行度、retrieval 和 reviewer 都不同。

### 新服务器的已核验状态

以下检查均为只读，使用 `ssh -p 35249 root@10.130.136.14`，未读 secret/config 值、未启动任务。

| 项目 | 本次确认事实 | 是否可作为明日实验 | 当前结论 |
| --- | --- | --- | --- |
| 系统与 Lean | Lean `4.29.1` 与 `4.32.0` 均已安装；`/root/guangxuan` 默认 Lake 为 `4.32.0` | 需建立独立 v4.29.1 target workspace | 4.29.1 可用，但现有项目不能自动等价于 NLLEAN50 target |
| GPU | 一张 RTX 2080 Ti，11,264 MiB；检查时 0 MiB、0% utilization | 可用于后续小规模 run | 单卡资源可用；尚未承诺模型部署 |
| `/root/guangxuan` | Lean 项目目录存在；`lean-toolchain` 为 4.32；git 无可解析提交，文件当前均为 untracked | 不能直接做可复现来源 claim | 先补 source commit/hash，并为 NLLEAN50 另建 v4.29.1 workspace |
| `m2f_agent` | M2F-inspired Stage-2 verifier-guided repair 实现存在：planner、executor、repair、`trace_state`、事件日志；自身无 `lean-toolchain`，继承父目录 v4.32 | 可作工程 adapter 候选 | 不是原论文 runtime 的直接复制；接入时必须显式指定 v4.29.1 target |
| `inspect` 预检 | `Guangxuan/Benchmark.lean` 有 20 个 open holes；`baseline_ok=true`、`baseline_errors=0` | 可在汇报中展示 | 只验证了 benchmark 和 Lean 基线；没有模型调用 |
| 已有 M2F run | 目录 `runs/gpt54mini_formal_part1/20260720T105252Z-a1df1d0f` 存在，但 `candidates=0`、`calls=0`，无 summary/checkpoint | **不能**作为成功或失败结果 | 是未完成 preflight，不是 empirical run |

> **下载包预检：** 五个 FormalArXiv workspace 的 `lean-toolchain` 都是 `v4.30.0-rc2`，且 manifest 仍指向上游机器的绝对 Mathlib path；Formal Conjectures 的 pin 是 `v4.27.0`。所以“下载后在 v4.29.1 编译”是迁移/normalization 工作，而不是直接执行上游 build。
> **来源 hash 核验：** 下载归档中 20 个 Formal Conjectures 与 30 个 FormalArXiv candidate source file 的 SHA-256，均与 `candidates.jsonl` 的 `upstream_sha256` 一致（50/50）。
> **v4.29.1 迁移探针：** 已将 `ASharp-lean` 在临时目录改指 NLLEAN50 pinned Mathlib，并以直接 Lean `v4.29.1` Lake 重新构建完成（8295 jobs、仅 lint warnings）。`AGeneralizedTrace-lean` 也已在同一目标环境完整重建（8432 jobs）；唯一兼容性修改已固定为 `environment/migrations/AGeneralizedTrace-v429.patch`。其他三个 workspace 尚未重建。这证明迁移路线可行；但不是 50 条 gold reference 的验收。
> `ASharp` 的 8 个 NLLEAN50 selected declaration（1 definition + 7 proof reference），以及 `AGeneralizedTrace` 的 3 个 declaration（`NL50-DEF-003`、`NL50-PRF-014`、`NL50-PRF-015`）均已在各自 context 逐个 `#check` 成功。后 3 条的独立编译记录在 [`20260720_AGeneralizedTrace_v429_declaration_compile.jsonl`](../../Experiment/benchmarks/NLLEAN50/reports/20260720_AGeneralizedTrace_v429_declaration_compile.jsonl)；它们是声明级迁移证据，尚未进入 50/50 gold 门禁。

### 由易到难的落地选择（按新服务器更新）

| 选择 | 为什么可落地 | 最小可交付物 | 风险/前置条件 |
| --- | --- | --- | --- |
| **M2F 一目标、无模型 preflight** | 新服务器已有 benchmark、`trace_state` 和基线验证 | source hash、20-hole 清单、第一目标的 tool trace | 当前 git 无有效 HEAD；先补 provenance |
| **M2F 一目标 API smoke** | controller 已有 planner/executor/repair 边界 | `1 plan × 1 attempt` 的完整 events、candidate、Lean 结果 | 需要单独冻结模型与预算；不得把试跑写成 benchmark 结果 |
| **M2F 接入 NLLEAN50（非计分 smoke）** | 四条件 schema 和 Lean v4.29.1 target 已定义 | 每 track 2 条的 inputs、trajectory、compile result | 先完成 source hash 与 50/50 reference compilation |
| **M2F C3 全量评测** | plan/execute/verify/repair 分层可直接映射到 C3 | 50 条 C3 valid/cost/error report | 只与 C0--C2 的同合同结果一起解释 |

## 3. 这些工作中，agent 管线如何设计，具体 pipeline 是什么？

下面把 `LEAN_AUTOFORMALIZATION_AGENT_SURVEY` 的核心内容直接纳入本报告。首先须区分四类任务：statement autoformalization、proof autoformalization、固定 statement 的 ATP、project formalization。Lean 的 parser、elaborator、typechecker、kernel 提供前四层硬信号；faithfulness、proofability、repository stability 是后续三层，不能被一个 compile rate 合并。

| 工作 | 实际 pipeline | 可复用的最小单元 |
| --- | --- | --- |
| **PDA** | NL/Lean statement/proof/environment -> Lean compile -> first-error / outcome 标签 -> verifier-filtered training record | first-error、过程标签；不是在线 repair loop |
| **FormalAlign** | NL + candidate Lean -> token certainty + representation similarity -> alignment score -> triage | 候选语义风险排序；不是 semantic proof |
| **Signal-Coverage / SAF** | generation -> Lean elaboration -> semantic judge -> `TS/SO/TO/BF` 与逐项 transition | validity × faithfulness 四格、`UNKNOWN`、转移表 |
| **FormalRx** | NL + candidate -> SCI JSON（verdict/category/location/correction）-> 可选 self-refinement -> 复查 | 结构化 semantic diagnosis；不能直接当 gold reviewer |
| **A Minimal Agent** | proposer(题目、候选、feedback、memory) -> 可选 tools -> Lean -> anti-cheat/reviewer -> memory -> next round | `Proposer/Compiler/Reviewer/Memory/Tools` 接口 |
| **Mechanic** | informal proof 审阅 -> Lean proof -> error repair -> primary-error Sorrify -> subgoal -> recursive proof -> assembly | primary-error locality、no-progress stop、subgoal/assembly |
| **APOLLO** | failing proof -> syntax refiner -> localization/Sorrifier -> auto solver -> LLM subproof -> assembler -> recursion | local block repair、solver-first、proof-tree trace |
| **OpenProver** | planner/whiteboard/budget -> parallel worker -> verify/search/store -> blind verifier -> verified item repository -> resume | action/state schema、verified-only memory、trace isolation |
| **Numina** | coding controller -> Lean-LSP/MCP observation + local lookup -> informal planner -> Blueprint DAG -> subagent -> verifier | tool schemas、LSP observation、context isolation、账本 |
| **M2F** | task/benchmark -> plan -> execute candidate -> Lean verify -> targeted repair/revert -> events/checkpoint/summary | plan/execution/repair 分层；acceptance gate |
| **LeanMarathon** | Blueprinter -> declarations/prose/DAG -> CI/reviewer -> workers -> PR/CI -> refiner | artifact-centered memory、DAG、CI gate |

### 已部署 M2F adapter 的真实 pipeline

新服务器上的实现是透明的 M2F-inspired Stage-2 repair，而不是未经验证地宣称“原论文已复现”。它维持 matched statement，不允许把目标命题替换掉；只接受 **零 Lean error 且 target hole 数恰好减少 1** 的局部候选：

```text
Benchmark.lean (20 open holes)
  -> baseline Lean verify
  -> trace_state 读取精确目标
  -> Planner：给出 target-local plan
  -> Executor：产生 candidate/local patch
  -> Lean verify
  -> success: 0 error 且 hole_count -1，写入 verified artifact
  -> otherwise: revert，使用 diagnostic 进入 bounded repair/stop
  -> append-only events + candidates + calls + checkpoint + summary
```

其 `inspect` 已证明“基线能编译、目标可定位”；现存 run 没有 model call/candidate，因此当前只能说 pipeline 的**预检路径**存在，不能说修复能力已验证。

### 跨论文可抽取的公共模块

- `TaskRecord`：自然语言、imports、环境版本、hidden gold、risk 与预算；只向模型暴露 `PromptTask`。
- `ModelClient`：`generate(task, observation) -> candidate`；fixture/replay/provider 应共用 schema，provider 必须记录 model ID、raw response 与 usage。
- `LeanRunner`：返回 stdout/stderr、exit、timeout、wall time，而不替代语义判断。
- `DiagnosticParser`：原文永久保存，附加 parser、identifier/import、type、typeclass、metavariable、tactic、timeout 分类。
- `RepairPolicy`：在 repair/retrieve/review/stop 之间选动作；无进展或预算耗尽必须停止。
- `Retrieval`：definition/API、premise、相似形式化、verified repair 均可查；必须可以 abstain，并记录 query、index revision、hits、是否采用。
- `SemanticReviewer`：输出 verdict、category、location、rationale、confidence、`UNKNOWN`；自动 reviewer 只是辅助观测，正式标签仍来自盲审/裁决。
- `TrajectoryStore`、`BudgetManager`、`Evaluator`：保存每步事件与 hash；同时统计 validity、faithfulness cell、time-to-valid、cost、failure taxonomy 和 item-level transition。

核心研究缺口不是少一个角色，而是在同一任务、同一模型、同一环境与同一预算下，尚缺对 compiler feedback、representation、retrieval、reviewer 和 memory 的**因果归因**。

## 4. 当前收敛为 M2F 复现与四条件 NLLEAN50 评测，应如何设计？Codex 开发需要多少时间？

不再建设覆盖多篇工作的通用多 Agent。最小公共层只服务同一 `TaskRecord`、同一 Lean 环境、同一记录格式下的四个条件；C3 是 M2F 的 planner/executor/verify/repair 复现 adapter。现存服务端实现是 **M2F-inspired Stage-2 repair**，因此在固定 M2F source hash 并补齐 NL-to-Lean 入口前，不能称原论文端到端的无改动复现。

```mermaid
flowchart LR
  A[NLLEAN50 PromptTask] --> B{C0/C1/C2/C3}
  B -->|C0 bare LLM| C[one-shot candidate]
  B -->|C1 Codex 5.6 MCP off| D[one-shot candidate]
  B -->|C2 Codex 5.6 Lean MCP on| E[tool observations and repair]
  B -->|C3 M2F adapter| F[plan execute verify repair]
  C --> G[fixed Lean v4.29.1 runner]
  D --> G
  E --> G
  F --> G
  G --> H[diagnostic parser]
  H --> I[per-item trajectory and evaluator]
```

| 条件 | 模型/工具边界 | 对应评估视角 | 关键控制 |
| --- | --- | --- | --- |
| C0 `bare_llm` | 待冻结的裸 LLM；单轮、无工具、无编译反馈 | 不带工具调用的模型 | model ID、prompt、token cap、输出数固定 |
| C1 `codex_5_6_without_lean_mcp` | Codex 5.6；Lean MCP 关闭；无编译反馈 | 非形式化专用的通用商业模型 | 与 C2 完全同模型、prompt、预算 |
| C2 `codex_5_6_with_lean_mcp` | 同一 Codex 5.6；仅开放固定 Lean MCP | 带 Lean MCP 的通用商业模型 | MCP manifest、Lean call cap、工具日志固定 |
| C3 `m2f_adapter` | M2F planner -> executor -> Lean verify -> bounded repair | 定制化 Agent 管线 | M2F source hash、修复轮数、statement diff 与预算固定 |

所有条件都写入同一 candidate schema、content hash、Lean stdout/stderr、first error、calls/tokens/cost/time、stop reason 和逐题 trajectory。C1--C2 是唯一直接的 MCP 因果对照；C3 是端到端系统对照，必须同时报告其额外工具与修复预算。

| 工作包 | Codex 纯工程时间 | 前置条件 |
| --- | ---: | --- |
| 统一四条件 run schema、统计表和 replay test | 4--8 小时 | 现有 harness 可复用 |
| NLLEAN50 50 条 Lean v4.29.1 normalization/compilation | 与样本迁移难度相关 | pinned sources、环境 lock；完成前不计分 |
| C1/C2 Lean MCP adapter 与 manifest/trajectory | 0.5--1 天 | 可用的 Codex 5.6/MCP access path |
| C3 M2F source provenance、NL 入口与受限 repair adapter | 1--2 天 | M2F source hash 与可复查运行时 |
| 50 条真实四条件评测与复核报告 | 约 1--3 天（不含模型排队） | 模型/预算合同、50/50 reference compilation |

## 5. 四条件能给出什么结论？Lean 编译器错误信号可观测什么？

结论范围严格限于 `Lean validity`、工具效应、失败类型和成本；没有人工语义协议时，`natural_language_faithfulness` 统一标记为未测量，不能用 compile pass 替代。

| 比较 | 可支持的结论 | 不能支持的结论 |
| --- | --- | --- |
| C0 vs C1 | 裸 LLM 与 Codex 5.6 无工具条件在同一数据集/预算下的有效性与成本差 | 不能归因于某一个 Lean 模块 |
| C1 vs C2 | 固定 Lean MCP 在同一 Codex 5.6、同一 prompt/budget 下对 first/final compile validity、成本和错误迁移的影响 | 不能推出自然语言语义更忠实 |
| C2 vs C3 | M2F 的计划与 verifier-guided repair 在系统预算下是否换得更高 final validity | 不能把差异归因于单一 planner 或 repair 函数 |
| 四者整体 | 四类实际使用范式在 theorem/definition/proof 三 track 的效率前沿 | 不能与跨论文 headline score 排名 |

| Lean 信号 | 可观察的工程问题 | C2/C3 可记录的动作 | 不能推出的结论 |
| --- | --- | --- |
| parser error | 输出格式/语法错误 | 最小格式修复 | 不代表数学理解错误 |
| unknown identifier/import | API、namespace、import 或版本问题 | MCP lookup / import edit | 不代表工具必然改善所有题目 |
| type mismatch / typeclass | binder、对象、结构假设不匹配 | 展示 declaration/context 后局部 repair | 修好不等于 NL 对齐 |
| unsolved metavariable | 隐式参数、universe 或 placeholder 不唯一 | 显式参数/typed sketch | 不等于命题忠实 |
| tactic/proof failure | 固定 statement 下的证明搜索失败 | M2F targeted repair / stop | 不能倒推 statement 错误 |
| compile pass | parser/elaborator/typechecker/kernel 接受 | 记为 valid，冻结 candidate hash | **不是 faithfulness certificate** |

固定报告每个 track 的 `first_pass_validity`、`final_validity`、C1->C2 paired transition、C2/C3 成功集合 overlap、错误 taxonomy、model/Lean/MCP calls、tokens、cost、wall time、rounds 与 statement diff。若 C2 在 C1 同预算下提高 final validity，才可称“固定 Lean MCP 带来工具效应”；若 C3 更高，只能称“该系统预算下的端到端优势”。

## 6. 如果明天下午（约 20 小时）汇报，能汇报什么？最低限度与最高限度的完成是什么？

### 明天可以诚实汇报的内容

- 数据状态：NLLEAN50 为 20/5/25；50 条内部文本已物化；唯一运行门禁是 Lean v4.29.1 50/50 clean compilation，当前仍是 `0/50`。已取得 11 条 source declaration 的独立迁移/`#check` 证据（ASharp 8 条、AGeneralizedTrace 3 条），但它们不替代 normalized gold artifact 验收。
- 方案收敛：不再泛化比较 21 篇工作，只以 M2F 为定制 Agent 基线，和 C0--C3 四种实际使用范式比较。
- 工程边界：M2F-inspired service pipeline 已能 inspect 20 个目标、Lean baseline 0 error；现存 run 为 0 calls/0 candidates，不能冒充效果。
- 评测合同：C1/C2 共享 model/prompt/budget，所有条件共享 50 条任务、Lean version、trajectory 与成本字段。

| 层级 | 最低/最高内容 | 可作结论 |
| --- | --- | --- |
| **最低限度（明日应完成）** | 本文档；10 页 PPT；数据文本/编译门禁、M2F pipeline、C0--C3 表、指标与结论规则 | 问题、可复现合同和决策路线明确；无模型效果 claim |
| **较强完成** | 50 条全量 compilation 或至少可复查 migration dashboard；四条件 runner/schema 和 2 条/track non-scored smoke | 工程闭环已就绪，仍不能把 smoke 写成 benchmark 分数 |
| **最高限度** | 50/50 compile 后的全量 C0--C3 运行与逐题 trajectory/cost 报告 | 可报告限定于该 setup 的 Lean validity/tool-efficiency 结论 |
| **不应承诺** | faithfulness、M2F 原论文端到端复现、跨论文 SOTA | 本轮没有相应独立证据 |

## 7. 与直接复现 M2F 后控制 module 开关相比，额外工作量有多大？有必要吗？

结论：**当前不做通用 Agent；只做能支持 C0--C3 公平对照的薄评测层，且有必要。** 直接运行 M2F 只能回答“该 M2F adapter 能否工作”；没有统一输入、预算和 trajectory，无法与裸模型/Codex MCP 条件比较。

| 路线 | 额外工作 | 能得到的结论 | 局限 |
| --- | ---: | --- | --- |
| 直接 M2F 复现/运行 | 低到中 | M2F pipeline 是否能在固定 Lean 环境产生 valid candidate | 与其他三种范式不可比；现有实现尚非原论文端到端等价 |
| M2F + 四条件薄评测层 | 中（约额外 0.5--1 天） | 同任务/环境/指标下，C0--C3 的 validity、成本、错误迁移和工具效应 | C3 仍是系统级而非单模块归因 |
| 构建可插拔通用多 Agent | 高（数天到数周） | 多工作统一框架的可扩展性 | 当前研究问题被工程复杂度淹没 |

因此，直接使用 M2F 可以先得到有价值的工程结论；但若要回答“Lean MCP 是否有效、M2F 是否值得额外成本”，四条件薄层是最小必要增量。M2F 原论文级复现、更多 module ablation 和语义评估均后置。

## 8. 做成 20 分钟 PPT，需要多少内容？面对有 Lean 经验的听众，如何避免因不熟悉而露怯，并体现工作重要性？

20 分钟适合 **10--11 页**，一页只承担一个可核查结论。听众已有 Lean 使用经验时，不花时间解释 Lean 语法或 tactic；重点放在他们熟悉但论文常混淆的边界：**kernel/compile 证明形式有效性，不证明自然语言命题没有漂移。**

| 页码 | 标题与内容 | 时长 |
| ---: | --- | --- |
| 1 | 问题：在同一 NLLEAN50 上，工具、通用模型与 M2F agent 哪个值得额外成本 | 1.0 min |
| 2 | 当前资产：NLLEAN50 文本目录、本地静态站点、新服务器 M2F preflight | 1.5 min |
| 3 | 数据合同：20/5/25、文本已物化、Lean v4.29.1 `0/50 -> 50/50` 唯一门禁 | 2.0 min |
| 4 | 聚焦文献与选择理由：只保留 M2F 的 plan/execute/verify/repair | 2.0 min |
| 5 | M2F adapter 的真实 pipeline、已核验 preflight 与未完成 run 边界 | 2.0 min |
| 6 | 四条件：C0 bare LLM、C1 Codex MCP-off、C2 Codex Lean MCP-on、C3 M2F | 2.0 min |
| 7 | 公平性：同一任务、Lean 环境、prompt/budget（C1/C2）与 trajectory 字段 | 2.0 min |
| 8 | 指标：first/final validity、错误迁移、calls/tokens/cost/time；faithfulness 未测量 | 2.0 min |
| 9 | 结论规则：C1/C2 MCP 因果对照；C3 仅作系统级优势比较 | 1.5 min |
| 10 | 明日最低/最高完成与下一道 gate | 2.0 min |

避免露怯的做法是：不装懂所有 Lean API；每个判断都绑定数据文件、test、trajectory、source hash 或 server inspect artifact；主动分开 `compile`、`faithfulness`、`proofability/repository correctness`；不报跨论文排行榜；把未知写成下一道 gate。这样工作的重要性不是“又搭了一个 Agent”，而是把 M2F、Codex MCP 与裸模型放到同一可审计合同里，回答“工具与 agent 的增益是否值得它们的额外成本”。

---

## 附：本次核验的文件与命令性事实

- `NLLEAN50` validator：50 条 candidate 结构校验通过；warnings 仍提示 license、source date、mapping confidence 与 `internal_step` 风险。
- `Experiment/benchmarks/NLLEAN50/tests`：12 项测试通过。
- `Experiment/agent_harness/tests`：12 项测试通过。
- P00 的环境是本地 Lean `4.28.0-rc1`；不能与 NLLEAN50 的 Lean `4.29.1` target 混同。
- 新服务器 M2F 的 inspect 为无模型调用；现存 run 的 0 calls/0 candidates 是“不完整”的事实，而非零成功率。
- 远端检查未读取 secret/config 值，未安装依赖，未启动/停止任务，未改动服务器文件。

### 核心证据索引

- [`Experiment/benchmarks/NLLEAN50/README.md`](../../Experiment/benchmarks/NLLEAN50/README.md) 与 [`STATUS.md`](../../Experiment/benchmarks/NLLEAN50/STATUS.md)：数据边界、20/5/25、冻结门禁。
- [`Task/CURRENT_OBJECTIVE.md`](../../Task/CURRENT_OBJECTIVE.md) 与 [`Task/APPROVED_PLAN.md`](../../Task/APPROVED_PLAN.md)：真实模型调用的授权边界。
- [`Experiment/agent_harness/README.md`](../../Experiment/agent_harness/README.md)、[`SCHEMA.md`](../../Experiment/agent_harness/SCHEMA.md)、[`runner.py`](../../Experiment/agent_harness/lean_agent_harness/runner.py)：已实现模块和 event schema。
- [`Experiment/pilots/P00-compiler-feedback-micro-pilot/runs/offline-fixture/summary.json`](../../Experiment/pilots/P00-compiler-feedback-micro-pilot/runs/offline-fixture/summary.json)：离线 fixture 数字与环境。
- [`Paper/reports/LEAN_AUTOFORMALIZATION_AGENT_SURVEY.md`](LEAN_AUTOFORMALIZATION_AGENT_SURVEY.md)：本报告已嵌入的任务边界、系统 pipeline、公共模块和受控评测核心。
