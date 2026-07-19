# Batch 03：Feedback / Repair 论文综合

本批覆盖 P0009 PDA、P0031 APRIL、P0032 APOLLO、P0019 Mechanic 与 P0038 OpenProver。五篇 PDF 均在 2026-07-16 实际下载、`pdftotext -layout` 通读，并用 `read-paper` 技能提取/目视核对关键图表。结论只使用对应 PDF、明确审计的代码/数据 revision；未说明的字段保留 unknown。

## 1. 共同问题边界

五篇工作其实落在两个不同层级：

| 层级 | 论文 | 输入 | 主要反馈 | 输出 |
|---|---|---|---|---|
| 数据/训练 supervision | P0009 PDA、P0031 APRIL | NL/Lean pair 或 failing proof + diagnostics | first-error/compiler labels | verifier 或 single-shot repair model |
| 在线 agent repair/search | P0032 APOLLO、P0019 Mechanic、P0038 OpenProver | theorem + proof attempt/goal | Lean errors、local goals、LLM critiques | recursively repaired/verified proof |

P0009 的 compiler feedback 服务于 autoformalization data filtering；P0031 将 compiler feedback 直接作为 repair input；P0032/P0019 将失败证明结构化为 subgoal；P0038 则把 Lean 放进更大 Planner-Worker memory loop。不能用同一个“proof repair accuracy”数字横向比较它们。

## 2. 反馈信号梯度

从最粗到最细，反馈信号大致为：

1. **最终 compile/fail：** P0009 OSV、P0038 final verifier。
2. **first error / source location：** P0009 PSV、P0031 APRIL、P0032 Sorrifier。
3. **typed local goal / tactic state：** P0031 输入、P0032 recursive subgoal、P0019 extracted subgoal。
4. **完整 proof tree + memory + independent critique：** P0019、P0038。

细粒度反馈不自动等于更强结果。P0019 明确展示错误 subgoal 可能逻辑不可证；P0038 的 Verifier 只生成 NL critique，尚未做人工 faithfulness audit。后续实验需记录每层信号是否真的被 action 使用，而不是只记录最终 Lean pass。

## 3. Repair action 对比

| 系统 | 保留的结构 | 修复单位 | LLM 调用策略 | 主要风险 |
|---|---|---|---|---|
| P0031 APRIL | mutation 前正确 proof 作为 target | 一次完整 proof | single-shot | synthetic mutation transfer |
| P0032 APOLLO | 已编译 proof blocks | line/block/sorry subgoal | solver 后 top-32 recursive calls | dynamic budget / component confound |
| P0019 Mechanic | formal proof spine + informal sketch | innermost error -> self-contained theorem | informal 16 rounds + formal 4 rounds + recursive subgoals | tiny benchmark / missing code |
| P0038 OpenProver | theorem discussion + repository items | worker task/lemma，最终 theorem | Planner steps + parallel workers | no component ablation |

P0032 与 P0019 都已占据“compiler-localized decomposition”主张。P01 若继续做 BoundaryPatch，必须把 novelty 限定到 typed local edit、action routing、minimality 或 fixed-budget causal evidence，而非再次提出 `sorry`/block repair。

## 4. 证据强弱与复现状态

| 论文 | 主要 evidence | 复现审计结论 |
|---|---|---|
| P0009 | FormL4 + Table 4/5/6 + 60 例人评 | 数据可得，但 Lean release、training code/checkpoint 缺失；README/PDF 数字漂移 |
| P0031 | APRIL + single-shot Table 2 + Appendix D | HF/PDF 行数漂移 260,125 vs 258,103；Qwen/code/environment 不完整 |
| P0032 | open APOLLO code + miniF2F tables + ablations | code/Lean pin 较好，模型/API/run manifest 与预算口径仍漂移 |
| P0019 | 竞赛表格、Sorrifier pseudocode、toy/real examples | 代码 URL、run traces、model/retrieval revisions 缺失；很难逐数复现 |
| P0038 | open code + one ProofNet table | 185-item manifest、commit、hardware、prompts/seeds 未冻结 |

当前最可操作的复现顺序是 P0032 -> P0038 -> P0031 dataset slice -> P0009 dataset slice -> P0019 component reimplementation。任何 cross-paper 数字都应先冻结 benchmark、Lean/Mathlib、模型 endpoint、token/compile-call budget。

## 5. 共同缺口

### 5.1 Synthetic-to-real transfer

P0031 的四类 mutation、P0009 的 compiler-valid outputs、P0032 的 benchmark proof failures 都不等于真实 human/agent error distribution。P0019 Appendix B.1 暗示真实 logical subgoal failure，P0038 只报 aggregate success。必须建立独立真实失败集，至少标注：syntax/type、wrong lemma/premise、wrong high-level strategy、context loss、version drift、semantic drift、timeout。

### 5.2 Budget fairness

P0032 的 sample/token budget 随递归 branching 变化，且 Appendix B 分 all-problem 与 assisted-only 两种口径；P0019 以 API dollars/time 比较闭源系统；P0038 只固定 generated tokens，允许 unlimited Lean calls；P0009/P0031 多为 single-shot 或 compile rate。统一 protocol 至少要同时固定：LLM output tokens、LLM calls、Lean calls、retrieval calls、wall-clock、parallelism、API cost。

### 5.3 Semantic and intent preservation

五篇都把 Lean kernel acceptance 作为硬门槛，却几乎不检查：repair 是否最小、是否保留 base proof intent、NL explanation 是否忠实、subgoal extraction 是否丢 premise。P0009 有最接近的 60/80 例人评，但样本小且 enhanced-vs-baseline 差异不显著；P0019 的 logical-error example 证明 LLM subgoal verifier 可能误判。需要 expert-labeled repair intent / subgoal equivalence set。

### 5.4 Causal component evidence

P0032 只有 Syntax/AutoSolver/LLM Re-invoker ablation，Sorrifier/Assembler 被排除；P0019 只 ablate informal stage 和 model；P0038 没有 ablation；P0009 没有 statement/proof/first-error input ablation；P0031 没有 diagnostics/local-state/no-feedback ablation。P10/P01 的实验设计应优先填这一空白。

## 6. 对项目的决策影响

- **P01 BoundaryPatch：** 高碰撞风险来自 APOLLO/Mechanic/APRIL。保留方向的唯一稳妥边界是 typed edit schema、局部性/最小修改约束、repair-vs-decompose router、以及真实失败 fixed-budget 评测。
- **P02 Sketch2Lean-IR：** PDA 已把 NL proof 当 context，但没有 explicit intermediate representation。IR 仍可做，但须与 compiler-feedback repair 的 downstream effect 分开。
- **P05 AdaRetrieve：** P0009/P0031 没有 proof-time retrieval，P0032/P0019 的 retrieval 未做 ablation，P0038 的 LeanExplore 只作为工具。adaptive retrieval 仍有空间，但要测 query/action causal gain。
- **P06 PatchMem：** APRIL 提供 paired repair records，APOLLO/Mechanic 提供 local repaired blocks；P0038 提供 verified Repository。新意必须是跨题、跨版本 replay 和记忆选择，而不是把 trace 存盘。
- **P10 AgentEvalLean：** P0032 与 P0038 是强 baseline。评测应统一 action/state/tool schema，记录 verifier、memory、parallelism、retrieval 与 compiler feedback 的边际贡献。

## 7. 最小共同实验协议

建议建立一个冻结 `FeedbackRepair-Real` benchmark：

1. 从 APRIL-like synthetic、APOLLO/Mechanic agent logs、human Lean edits、version-drift patches 各取 disjoint slices。
2. 固定相同 theorem、Lean/Mathlib revision、base model、prompt、temperature、output token、Lean-call、retrieval-call 和 wall-clock budgets。
3. 比较 no-feedback full rewrite、P0031-style single-shot、P0032 block repair、P0019 formal decomposition、P0038 planner-memory agent。
4. 输出 compile success、formal theorem preservation、edit locality、intent/subgoal equivalence、tokens/calls/time/cost、failure taxonomy 和 paired confidence intervals。
5. 对真实失败做 source-level dedup、时间切分和 pretraining overlap audit；发布 per-item traces 与 hashes。

在这套协议完成前，本批论文的准确结论是：compiler feedback 与结构化 decomposition 都是可靠的工程方向，但各自 headline success rate 还不能证明哪一种 representation、memory 或 agent policy 在真实 Lean proof engineering 中更优。
