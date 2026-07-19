# Batch 02：Retrieval Substrates and Routing 综合

本批覆盖 P0001 LeanDojo、P0025 LeanSearch v2、P0037 DRIFT、P0012 TheoremGraph 与 P0022 Numina-Lean-Agent。五篇 PDF 均在 2026-07-16 实际下载、用已安装 `read-paper` skill 做文本/资产提取，并目视核对方法图与关键结果页。以下只总结 PDF 中已核验的证据；代码、数据和服务可用性在各自 `reproduction.md` 分开审计。

## Executive comparison

| Paper | 检索单位 | 主要系统 | Verifier/反馈 | 最强证据 | 关键边界 |
|---|---|---|---|---|---|
| [P0001 LeanDojo](../literature/paper-capsules/P0001/analysis.md) | 局部 proof-state premise | DPR accessible-premise + ByT5 + best-first | Lean `initialize/run_tac` | ReProver random/novel Pass@1 51.2/26.3；R@10 38.4/27.6 | Lean 3 主 benchmark；step-level、无语义审计 |
| [P0025 LeanSearch v2](../literature/paper-capsules/P0025/analysis.md) | 全局 premise groups / declaration query | hierarchy informalization + embedding/reranker + sketch-revise | filter/judge；固定 8-round Lean loop | group Recall@10 46.1、Covered@10 30.4；FATE-H 20% | Mathlib-only；downstream 是最小单题 loop |
| [P0037 DRIFT](../literature/paper-capsules/P0037/analysis.md) | informal statement 的 concept dependencies | decompose -> top-1 retrieve -> illustrative theorem -> formalize | TC/BEq+ 只做评估，无在线修复 | ProofNet F1 13.77 -> 27.68；ConNF BEq+@10 6.76 -> 62.33 (GPT-4.1) | 固定 pipeline；MiniF2F retrieval 可伤害结果 |
| [P0012 TheoremGraph](../literature/paper-capsules/P0012/analysis.md) | statement/declaration graph nodes + typed edges | slogan bridge + graph expansion + API/MCP | elaborated Lean graph；LLM link judge | 47,952 formal/informal matches；QR Recall@10 0.775 | 候选基础设施，不是可信 equivalence/proof DAG |
| [P0022 Numina-Lean-Agent](../literature/paper-capsules/P0022/analysis.md) | agent actions over files/goals/tools | general coding agent + MCP + LeanDex/Blueprint | kernel diagnostics, human/LLM tools | Putnam 12/12；A5 2,040 min、约 $1,000 | v1 单次高预算 showcase，组件因果性未测 |

## 1. Retrieval is not one task

这五篇工作的“retrieval”处于不同层级，不能把 Recall 或 solve rate 直接横向排列：

1. **P0001：局部动作条件检索。** 给定当前 proof state，目标是找到能推进下一 tactic 的 accessible premise。其关键变量是可访问性和 hard negative，而不是全局数学策略。
2. **P0025：集合值全局检索。** 给定整个 theorem，目标是恢复多个 premise groups；中间 reduction、抽象 machinery 和替代 proof routes 都可能需要先规划出来。
3. **P0037：声明生成前的依赖检索。** 输入是复杂 informal statement，先拆成 concept queries，再把 formal declarations 和 usage examples 提供给 formalizer。
4. **P0012：长期知识图谱/跨语料导航。** 节点和边是外部记忆，检索可以是 slogan、name/signature 或 graph expansion；下游任务各自需要不同信号。
5. **P0022：agent 的工具动作。** LeanDex 是众多可选动作之一，系统研究重点是何时调用工具、如何把结果和诊断/Blueprint 编排起来，而不是 retriever ranking 本身。

因此，P05 的“adaptive retrieval”必须先声明目标：local premise、global premise set、statement dependency，还是 agent tool routing。一个统一 top-k 指标会掩盖真正的作用范围。

## 2. Evidence ladder: from substrate to routing

证据强度沿着以下梯度上升，但每一步引入新的混杂因素：

`provenance substrate (P0001) -> isolated retrieval ranking (P0025/P0012) -> fixed downstream loop (P0025/P0037) -> autonomous agent routing (P0022)`

- **P0001** 证明可访问 premise provenance 和可靠 Lean 交互是可复用基础；它还展示 random split 与 novel-premises split 的巨大差距。
- **P0025** 是本批最干净的 retrieval-to-proof 证据：同一个固定 reflection loop 只替换 retriever，reasoning mode 的上游 group recall 排名与下游 proof success 排名一致。
- **P0037** 证明 retrieval context 能改变 statement 的 semantic correctness，但也明确展示 context overload/force-fitting。它把“检索更多”与“检索更合适”区分开。
- **P0012** 证明图边/名字/签名对 concept retrieval 有帮助，但 QR-tuned configuration 在 chained premise 上从 0.224 降到 0.165，说明转移不能想当然。
- **P0022** 把检索嵌入 general coding agent，却没有相同 base model/预算下的组件因果消融；12/12 应视作能力上限而不是 routing 证明。

## 3. Shared design principles

### 3.1 Structured context beats raw strings

P0001 的 fully qualified premise + accessible mask、P0025 的 kind/signature/value/informal description、P0012 的 typed edge/name/signature、P0037 的 formal anchor + illustrative theorem，都说明仅把一段自然语言丢给 dense encoder 会损失形式结构。P0022 的 LeanDex 也试图把自然语言 query 映射到实际 Lean objects，而不是让模型猜名字。

可复用结论：检索记录至少应包含 `query_type`、`formal_signature`、`declaration_kind`、`source/version`、`accessibility`、`edge provenance`；这些字段必须进入日志，即使 embedding 本身不使用它们。

### 3.2 Granularity must match the downstream action

P0001 的 premise selection 以 tactic state 为粒度，P0025 的 sketch 以 proof strategy 为粒度，P0037 的 subquery 以 concept 为粒度。P0025 明确观察到 premise-selection baselines 在 global premise groups 上低分是 scope mismatch，而非简单的模型弱。P0012 的 MathlibMPR 负迁移提供了同样的证据。

路由策略应先预测“当前需要哪种粒度”，再决定 retriever；不能用一个 retriever 的分数作为所有阶段的通用奖励。

### 3.3 Empty / abstain is an information signal

P0025 的 filter 可以返回空集，judge 因而区分“检索到但不支持”与“没有可用候选”；这让 sketch reviser 能重路由。P0037 没有 abstain，故在低依赖 MiniF2F 上容易把无关 context 强行塞进 prompt。P0012 的 `wrong` link 标签也相当于跨语料 abstain。P05 应把 `empty`, `low-confidence`, `wrong-type`, `version-mismatch` 作为一等动作，而不是强制 top-k。

### 3.4 Verifier feedback changes the value of retrieval

P0001/P0025 的 Lean state/compile feedback 是 proof-time signal；P0037 只有离线 TC/BEq+；P0012 的 graph edge 主要是静态记忆；P0022 才把 diagnostics、goal inspection、search 和 Blueprint revision 放入自主循环。当前缺口是把这些信号统一成可学习的 routing state：错误类别、局部目标、最近检索收益、候选是否已在当前文件可访问、以及剩余预算。

## 4. What the numbers actually establish

### 4.1 Local premise selection

P0001 的 ReProver 在 random split 上 R@10 38.4、Pass@1 51.2，在 novel-premises 上降至 27.6、26.3；no-retrieval 仍有 47.6/23.2。结论是 retrieval 有增益，但 unseen premise/generalization 仍是主要瓶颈。任何新 router 都应报告两个 split，并区分 candidate recall 与 proof success。

### 4.2 Global premise retrieval

P0025 在 fair-810 上 nDCG@10 0.623、Recall@10 0.780；MathlibMPR reasoning group Recall@10 46.1、Covered@10 30.4。固定 loop 的 FATE-H success 20% 高于 INF-X 16%、no retrieval 4%。这是本批最直接支持“上游 retrieval quality 可传播到 proving”的结果，但仅在单 theorem、8 reflection rounds、Mathlib 条件下成立。

### 4.3 Statement autoformalization

P0037 的 intrinsic retrieval F1 和 downstream BEq+ 同时提升，说明 decomposition + illustrative theorem 不只是 ranking trick。可是 MiniF2F 的平均依赖仅 0.43，额外 context 可能降低 BEq+/TC；P0037 的 Oracle Ensemble 显示理想的 per-item selection 仍有明显余地。P0012 的 24-target RAG 也把 evaluated correctness 从 5/24 提到 8/24，同时减少 tokens/tool calls；但 typecheck 22/24 并不等于正确。

### 4.4 Graph and cross-formality memory

P0012 的 deterministic informal edges precision 98.8%，notation edges 42.7%；不能把 union graph 当 ground truth。GPT-5.4 确认 47,952 exact-or-inexact matches，但 exact/inexact 合并是 retrieval 便利而非证明等价。Graph expansion 将 MathlibQR Recall@10 推到 0.775，却在 chained premise transfer 下降；候选数量和预算必须一起报告。

### 4.5 Agent-level routing

P0022 证明 general coding agent 能在严格 sequential/no-web 条件下完成 12/12 Putnam，但 A5 约 2,040 分钟、$1,000，且无重复/组件消融。它支持“tool routing 是值得研究的 action space”，不支持“LeanDex/Blueprint 各自带来多少增益”。

## 5. Failure and negative-result taxonomy

| Failure class | Evidence | Routing implication |
|---|---|---|
| Unseen premise / distribution shift | P0001 novel-premises drop | 检查 candidate accessibility/version；必要时 global search |
| Missing global reduction | P0025 MathlibMPR examples | 先生成 strategy sketch，再 local premise search |
| Diverse retrieval noise / force-fitting | P0037 ablation and MiniF2F failures | 选择 no-retrieval 或 illustration scaffold；不要盲增 k |
| Name/signature blind spot | P0012 `Lattice` / structures/classes | 加 name/signature channel 或 typed graph parent |
| Wrong/inexact cross-formality link | P0012 GPT judge examples | 将 exact/inexact/wrong 分开，禁止直接写入 proof memory |
| Tool/context overload | P0022 A5 and type-level failure | subagent/Blueprint/context compression；预算感知停止 |
| Static graph staleness | P0012 evolving Mathlib snapshots | 记录 commit/source license，版本不匹配时 abstain |

共同结论是：失败不应只记为 `proof failed`。至少要保存 retrieval miss、wrong candidate、context distraction、type/elaboration error、library absence、budget exhaustion、semantic drift、statement edit 等标签。

## 6. Reproduction and benchmark quality

| Dimension | Strongest source | Remaining gap |
|---|---|---|
| Historical provenance | P0001 commits and JSON schema | Lean 3/4 version split and current build friction |
| Retrieval metric protocol | P0025 fair snapshots, group/route labels | Hosted index/model snapshots not frozen |
| Semantic output check | P0037 BEq+; P0012 exact/inexact judge | Reference dependence and limited human calibration |
| Graph memory | P0012 typed edges and license metadata | Full-scale release is license-filtered and costly |
| Agent trajectory | P0022 architecture and budgets | No seeds, raw logs, matched component controls |

对项目实验，最低 reproducibility contract 应同时冻结：Lean/Mathlib commit、declaration/index hash、model endpoint/version、prompt、temperature/seed、retrieval/compile/token/wall-clock budgets、parallelism、source/license provenance，以及每步 trajectory JSONL。

## 7. Implications for candidate projects

- **P05 AdaRetrieve：** 仍有空间，但主张必须是“何时/什么粒度/多少候选/何时停止”，而非新 embedding。以 P0001 local、P0025 global、P0037 statement、P0012 graph 作为四种 retriever family，在同一 fixed prover/agent 上做 budget-matched routing。
- **P10 AgentEvalLean：** P0022 是直接架构 foil；应把 retrieval、compiler feedback、memory/Blueprint、discussion、subagent 作为可切换因素，做 paired factorial attribution。不要以更高的 Putnam solve rate 单独宣称 agent innovation。
- **P04 ProvableForm：** P0037/P0012 表明 retrieval context 会改变 semantic correctness；需要把 faithfulness/BEq+ 与 downstream proofability 分成两个 gate。
- **P08 LemmaMiner：** P0001 provenance + P0012 typed graph 可作为 repeated-failure/lemma neighborhood substrate，但必须验证跨任务 reuse，而非只报告 graph recall。
- **P01/P03/P06/P09：** 本批进一步提高 generic repair、standalone critic、generic memory、generic repo-agent 的碰撞风险；若继续，应缩小到 representation/causal protocol，而不是重复系统包装。

## 8. Minimal batch-follow-up experiment

建议建立一个不修改主 registry 的独立 pilot manifest，包含同一 Lean 4 项目/版本下的三类任务：

1. **Local proof repair slice：** P0001-style proof states with accessible masks.
2. **Global premise slice：** P0025-style premise groups with original/alternative routes.
3. **Statement slice：** P0037/P0012-style natural statements with TC + BEq+/expert labels.

在同一 base model、总 output tokens、Lean calls、retrieval calls、wall-clock 和 no-web 条件下，比较：no retrieval、fixed local top-k、global sketch retrieval、DRIFT decomposition+illustration、typed graph expansion、verifier-aware router。路由器可以 abstain；所有候选/空集/错误/版本信息写入 JSONL。主要终点应是：

- fixed-budget proof success / BEq+ correctness；
- retrieval group recall and candidate precision；
- semantic errors and statement-preservation rate；
- tokens, calls, latency, dollar cost；
- per-item routing regret relative to an oracle ensemble.

## 9. Batch decision

本批支持一个清晰但有限的结论：**retrieval 的价值取决于检索粒度、结构化上下文和 verifier-aware abstention；固定 top-k 或单一图信号不是通用解。** P0001 提供可靠 substrate，P0025 提供最强 fixed-loop causal evidence，P0037 提供 semantic/routing heterogeneity，P0012 提供 typed graph memory 与负迁移，P0022 提供 agent action-space 但尚未提供因果归因。P05 可以继续，但必须以 matched-budget adaptive routing 为核心；P10 应把本批的工具/状态/预算 schema 纳入统一 attribution benchmark。除非完成上述三切片 pilot，否则不要把“更高 retrieval recall”包装成 downstream agent 或 semantic correctness 的新贡献。

