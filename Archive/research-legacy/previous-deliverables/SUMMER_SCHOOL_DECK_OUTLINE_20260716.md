# 暑校汇报 Deck 大纲（15-20 分钟）

## 1. 动机（1.5 分钟）

- Lean 通过编译是必要条件，但不是充分条件：类型、语义、可证明性和仓库一致性是不同的评测契约。
- AAAI 的 LeanSpec 改进的是 retrieval representation，不是 theorem meaning 或 Agent architecture 的证明。
- 核心问题：在相同预算下，哪些 Agent 组件真的带来贡献？

## 2. 研究图景（2 分钟）

- Autoformalization：FormalAlign、BPF、Signal-Coverage、FormalRx。
- Retrieval：LeanDojo、LeanSearch v2、DRIFT、TheoremGraph、LeanHammer。
- Agent/repair：A Minimal Agent、SorryDB、APOLLO、Mechanic、OpenProver、LeanMarathon、M2F。
- Benchmark：Lean-GAP、MathlibPR、VeriSoftBench。

## 3. 精确缺口（1.5 分钟）

展示证据层级：`编译 -> 语义 -> 证明 -> 仓库`。现有比较经常同时改变模型、token、调用数和 context；目前没有同时包含 semantic cell 与完整 trajectory 的 matched-budget factorial 评测。

## 4. 拟议系统与实验契约（2 分钟）

- 使用同一基础模型，并冻结 Lean/Mathlib revision。
- 动作空间：生成、检索、编译、修复、审核、记忆、停止。
- 条件组：最小单 Agent、+retrieval、+memory、+reviewer、+parallel。
- 指标：pass、TS/SO/TO/BF、成本、调用数、延迟和 failure taxonomy。

## 5. Lean/Agent pipeline 图（2 分钟）

```text
自然语言/源代码 + 固定仓库 revision
              |
        表示或候选生成
              |
可选 retrieval / memory ------> action log
              |
 Lean elaborator/compiler -----> goal/error observation
              |
语义 gate（AST/BEq+/专家）----> TS/SO/TO/BF/UNKNOWN
              |
   固定预算下的 repair/review/stop
              |
 proof/repository result + trajectory JSONL
```

## 6. Pilot P01：statement/AST/sketch（2 分钟）

- Lean-GAP v7，固定 `v4.29.1`/`5e932f9`。
- 比较 raw、grammar、SAF-style JSON IR 和 typed-hole sketch。
- 主指标：TS rate；次指标：TO/SO/BF 与 compiler cost。
- Go gate：TS 增加 8pp，或在不降低语义表现时减少 20% compiler calls。

## 7. Pilot P02：verifier/retrieval/repair（2 分钟）

- 100 个真实 SorryDB-2601 hole，逐任务固定版本。
- 比较 cheap tactics、无检索、固定局部检索和 adaptive router。
- 同一模型、token 和 compiler calls；记录所有 query 与 stopping failure。
- Go gate：相同成本下 pass 增加 5pp，或相同 pass 下 compiler calls 减少 25%。

## 8. Pilot P03：benchmark/semantic evaluation（1.5 分钟）

- 使用与 P01 不重叠的 Lean-GAP 子集，并按 source group 划分。
- 报告 TS/SO/TO/BF/UNKNOWN、proofability probe 和 blind expert audit。
- benchmark artifact 是主要产物；单一 compile rate 不是合格结论。

## 9. 当前证据，不是 preliminary result（1 分钟）

不要展示新的 pilot 数字，应展示已核验的文献事实：

- P0036：所有反馈方法都修复了 23/61 个 TO case，但也产生 semantic turnover。
- P0001/P0037/P0012：retrieval 的效果依赖数据划分和任务类型。
- P0018：零 `sorry` 的 CI 可以接受语义上没有意义的模型。

此页必须标注为“来自文献审计的证据；pilot 尚未运行”。

## 10. Failure analysis（1.5 分钟）

- API/identifier failure 与 semantic drift 的区分。
- wrong premise、context overload 和 version drift。
- budget exhaustion、重复调用、无效 tool call 和 stopping failure。
- judge disagreement 与 gold-specification error。

## 11. 下一步实验（1 分钟）

先完成 5-item preflight 和 hash 冻结，再按 P01、P02、P03 顺序运行。出现 novelty collision 或 contract failure 时立即停止或重构，而不继续堆叠实现。

## 12. 论文路径（1 分钟）

- 主 ICLR 论文：固定预算下的 Agent 因果评测。
- 可选第二篇：typed representation 或 adaptive retrieval，由 pilot 的信息增益决定。
- 发布 benchmark manifest、harness、trajectory、paired analysis 和 negative result。
