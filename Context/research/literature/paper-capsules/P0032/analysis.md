# P0032 精读：APOLLO

## 个人评价

- **创新性：** APOLLO 把 whole-proof generation 的失败证明保留下来，用 syntax normalization、`sorry` localization、automation 和 recursive subproof generation 做结构化 repair。它最接近 P01 的强系统 baseline。
- **技术亮点：** Sorrifier 将 compiler error 映射到最小 proof block；Auto Solver 先消化便宜目标；只有剩余 `sorry` 才重新调用 LLM。Appendix 给出预算口径、REPL baseline 和 component ablation。
- **核心警告：** headline gain 混合了更多递归调用、deterministic solvers、syntax rules 与 base-model reasoning。预算随 proof tree 动态变化，baseline 多取自原论文，且没有 paired fixed-compile-call study；因此不能把全部增益归因于“repair representation”。

## 1. Citation and version

Azim Ospanov, Farzan Farnia, Roozbeh Yousefzadeh. *APOLLO: Automated LLM and Lean Collaboration for Advanced Formal Reasoning*. arXiv:2505.05758v5, 4 November 2025. 本次读取 v5 PDF，SHA-256 `fa485da98d0e0a227ddbd82232c071ed284854f28e91b9fd14ce6ae5146c258d`，28 页。

## 2. Publication status

PDF 首页标注 39th Conference on Neural Information Processing Systems（NeurIPS 2025），官方仓库也以 `[NeurIPS 2025]` 标识。来源：PDF p.1；repository README。

## 3. Problem definition

给定 formal theorem 与 LLM 生成但不能通过 Lean 的完整 proof，利用 compiler diagnostics 保留已正确部分、隔离失败 sublemmas，并在用户给定 recursion depth $r$ 内返回无 `sorry`/`admit` 的可验证证明。来源：Abstract；Section 3；Algorithm 1。

## 4. Why the problem matters

主流 whole-proof pipeline 生成大量独立候选，只使用最终 binary verifier result；单个局部错误会让整个 proof 被丢弃。APOLLO 假设 base model 常已有正确 high-level sketch，局部修补比重新采样几千个完整证明更省 token/sample。来源：Introduction；Figure 1。

## 5. Inputs and outputs

- **输入：** theorem header/formal statement、initial proof attempt、REPL errors/warnings 与 source locations。
- **中间表示：** parsed nested proof blocks、sorrified proof、每个 `sorry` 的 local context/goal。
- **输出：** 重新组装且 Lean 通过、无 `sorry`/`admit` 的完整 proof；失败时受 $r$ 限制。

来源：Sections 3.1-3.5；Appendix A Algorithm 1。

## 6. Formalization granularity

初始 action 是 whole proof；repair granularity 是 failing line、nested proof block 或 unsolved goal。递归后每个 `sorry` 被提升为带局部 context 的 standalone sublemma。来源：Sections 3.2-3.4。

## 7. Lean/Mathlib version

所有论文实验使用 Lean `4.17.0`。审计仓库的 REPL submodule toolchain 同为 `v4.17.0`，lake manifest 固定 mathlib `5269898d6a51d047931107c8d72d934d8d5d3753`；APOLLO repo revision 为 `b6d94e872d3efbeba321ac82d36ca330af5ebfe7`。来源：Section 4；repo `lean-toolchain`/manifest。

## 8. Dataset construction

论文不构造训练集；评测从已发布 miniF2F、PutnamBench、ProofNet theorem statements 出发，由五类 base LLM 生成 proof attempts，再由 APOLLO 修复。仓库包含 benchmark JSONL/config，但 paper-result 对应的 item-level run manifest 未在 PDF 中给出。

## 9. Train/dev/test split

miniF2F 共 488，validation/test 各 244；论文只报 test。PutnamBench 报 658 题；ProofNet appendix 另做评测。没有 dev set 用于选择 syntax rules、recursion depth 或 solver suite，也未说明是否在 miniF2F-test 上迭代调参。来源：Section 4；Tables 2-3；Appendix C。

## 10. Contamination controls

沿用公开 benchmark splits，没有重新训练 APOLLO；但 base models 可能见过 miniF2F，论文未做 memorization audit。syntax-error corpus 与 regex rules 的构建来源未分离 train/test，recursion/solver selection 也没有独立 development protocol。来源：Section 4；Appendix A.1。

## 11. Method

1. **Syntax Refiner：** regex 修 Lean3/Lean4 关键词、括号、delimiter 等表面错误。
2. **Sorrifier：** 解析 nested blocks，按 REPL error location 删除 line/block 或插入 `sorry`，循环到含 `sorry` 的文件可编译。
3. **Auto Solver：** 尝试 `hint`、`nlinarith`、`norm_num`、`ring_nf`、`simp` 等，只保留真正关闭 goal 的结果。
4. **LLM Re-Invoker：** 对未关闭 `sorry` 抽取 local context，用 top-32 再生成，并递归执行全 pipeline。
5. **Proof Assembler：** 拼回原 proof，拒绝残留 `sorry`/`admit`，最终重新验证。

来源：Sections 3.1-3.5；Appendix A。

## 12. Agent state, actions, observations and tools

- **state：** 当前 Lean file、proof-block tree、recursion depth、已证明 sublemmas。
- **observations：** REPL diagnostics、source position、explicit typed goal/context。
- **actions：** regex edit、line/block deletion、insert `sorry`、run tactic suite、spawn subproof generation、assemble/verify。
- **tools：** Lean REPL/compiler、`hint`、built-in tactics、LLM generator。

没有跨题 persistent memory。来源：Figure 2；Algorithm 1。

## 13. Retrieval component

没有独立 premise retriever；local hypotheses、definitions、already-proven lemmas 随 subgoal 传入，Lean `hint`/automation 提供弱 symbolic retrieval。不能把 APOLLO 当作 AdaRetrieve baseline。

## 14. Verifier/compiler feedback

REPL 返回 complete error list、line/type/message；Sorrifier 用 source position 定位；explicit pretty-print options 暴露 coercion、instance、binder 和 metavariable types。若 theorem statement 自身 malformed，系统请求 fresh whole proof。来源：Section 3；Appendix A.2。

## 15. Memory

只保留当前 proof tree 和已验证 local lemmas；无跨问题 patch database、episodic replay、version-aware memory 或 learned repair cache。

## 16. Search/planning

搜索结构是递归 subgoal tree，而非 BFS/MCTS。每个未解决 subgoal top-32 sampling，深度由 $r$ 控制；总 sample budget 因 branching 不固定。来源：Sections 3.4, 4.1, 4.4；Algorithm 1。

## 17. Reward or selection signal

唯一 hard acceptance 是 Lean compile success 且无 `sorry`/`admit`。Auto Solver suggestions 只有 complete goal 才保留。没有训练 reward、reranker 或 learned value function。来源：Appendix A.3；Section 3.5。

## 18. Baselines

whole-proof models：o3-mini、o4-mini、Goedel-SFT、Kimina-Preview、Goedel-V2；tree-search references 包括 Hypertree、BFS-Prover 等。更直接的 baseline 是 o3-mini + raw REPL feedback repair，以及 Kimina + RMaxTS。多数 headline baseline values 取自原论文，并非统一环境重跑。来源：Tables 2, 8-9。

## 19. Metrics

verified theorem accuracy、sample budget、generated token budget、proof length；Appendix 还给最大/平均 sample/token budget。没有 compiler-call count、wall-clock distribution、API dollar cost、edit distance、locality、paired confidence intervals 或 failure recovery curve。

## 20. Main quantitative results

- Goedel-SFT：64.7% at 25,600 samples/12.7M tokens；+APOLLO 65.6% at mean 362 samples/179K tokens。
- Kimina-7B：70.8% at 1,024/4.5M；+APOLLO 75.0% at 307/1.3M。
- o3-mini：3.3% single sample，+APOLLO 40.2% with mean 8 samples。
- o4-mini：7.0% -> 46.7% with mean 15 samples。
- Goedel-V2：APOLLO 84.9% at 63 samples/344K，匹配 base @128 的 84.9%。
- PutnamBench Kimina：10/658 at 192/1.1M；APOLLO 11/658 at 108/579K。

来源：Tables 1-3, PDF pp.6-8。

## 21. Ablations

Table 4：o4-mini base 7.0%，Syntax-only 7.4%，AutoSolver-only 7.0%，LLM reinvoker-only 8.2%，Syntax+AutoSolver 20.5%，AutoSolver+LLM 10.2%，full 46.7%。Kimina base 63.1%，Syntax-only 63.1%，AutoSolver-only 63.5%，LLM-only 69.3%，AutoSolver+LLM/full 均 75.0%。Sorrifier 与 Assembler 被定义为不可移除，因此没有真正全组件 causal decomposition。来源：Section 4.5, Table 4。

## 22. Cost and compute

8 x NVIDIA A5000、128 CPU cores，subproof 默认 @32。Lean verification 约 6-200 秒，timeout 5 分钟；Kimina @32、16,384 context 在单 A5000 每题 700-2,000 秒，8 GPU 仍是 bottleneck。GPU hours、API cost、random seeds 和重复次数未报。Appendix B 有两种预算口径：all test problems 与 only APOLLO-assisted problems，数值不能混用。

## 23. Failure taxonomy

syntax error、Lean3/4 mismatch、unknown tactic/identifier、single invalid line、malformed nested block、open goal、hallucinated theorem statement、too-coarse solver tactic、incomplete proof sketch、wrong high-level strategy。Appendix F/G 给大量 repair examples，但没有对全部 test failures 做计数 taxonomy。

## 24. Semantic-faithfulness evaluation

不适用 NL-to-statement faithfulness：formal statement 固定，成功 proof 由 Lean 验证。仍未评价 repair 是否最小、是否保留 base sketch、是否使用 unintended axioms/unsafe options，或 regex edit 是否改变 logical intent。Assembler 的 no-`sorry` check 只覆盖一个重要风险。

## 25. Code/data availability

官方 MIT 仓库 `aziksh-ospanov/APOLLO` 可用，审计 commit `b6d94e872d3efbeba321ac82d36ca330af5ebfe7`；含 core Python、configs、datasets、scripts 与 REPL submodule。环境 pin 较好，但模型 API/version、paper run logs 和完整 result manifest 未冻结；README 的 Goedel-V2 token/gain snapshot 与 PDF v5 不同。

## 26. Reproduction difficulty

**中高。** Lean/Mathlib 与 code 可获得，miniF2F 核心 pipeline 可运行；但闭源模型、GPU/API budget、dynamic branching、未发布 run-level traces 和不同预算口径阻碍逐数复现。

## 27. Strongest contribution

将失败 whole proof 编译成可递归处理的 local proof obligations，并明确把 cheap solver 放在 expensive LLM 之前，给出 accuracy-budget 双指标。

## 28. Strongest limitation

最强 gain 来自一整套系统组合，且没有在相同 base model、compile calls、tokens、solver access 和 recursion budget 下把 typed-local repair 与 full rewrite 做严格 paired comparison。

## 29. Claims not supported by experiments

- “one to two orders token reduction”不能对所有模型/所有口径泛化。
- “repair mechanism is crucial”没有 Sorrifier/Assembler removal 或 matched-compute alternative localization。
- 对 tree-search 的互补性只在 limitations 提议，未实验。
- 更长 proof 不等于更深 mathematical reasoning；可能是 decomposition/assembly overhead。
- “model-agnostic”只在五类模型与有限 benchmarks 上测试，且 general-purpose/specialized gains 差异很大。

## 30. Direct implication for my project

P01 必须把 APOLLO 作为强系统 comparator，novelty 不能只是“用 compiler 定位并修复 subgoal”。可剩余空间包括 typed edit action、boundary representation、fixed-budget causal evaluation、minimality 和 real human/agent failures。P06 若做 PatchMem，需证明跨题 replay 超过 APOLLO 的 within-proof state。

## 31. Possible reusable implementation

- source-location-aware nested block parser；
- safe `sorry` localization 与 explicit-type pretty-print configuration；
- solver-before-LLM cascade；
- recursion-depth/sample/token accounting；
- no-`sorry`/`admit` final gate；
- Appendix C 的 raw REPL-feedback baseline prompt。

## 32. Novelty threat to each candidate project

| Project | Threat | Evidence and boundary |
|---|---:|---|
| P01 BoundaryPatch | **关键** | 已做 compiler-localized block repair、recursive subgoals 与 reassembly。剩余 novelty 必须落在 typed edit/locality/cost-causal evidence。 |
| P02 Sketch2Lean-IR | 中 | 利用 proof sketch，但没有显式 IR 或 statement elaboration model。 |
| P03 LeanSpec-Critic | 低 | statement 固定，只有 compiler gate。 |
| P04 ProvableForm | 低 | 不做 statement candidate selection。 |
| P05 AdaRetrieve | 低 | 无 premise retrieval/router。 |
| P06 PatchMem | **中高** | local repaired blocks 是 patch records，但无 persistent memory/replay。 |
| P07 DynAlignBench | 中 | 提供预算口径与 repair component benchmark，但污染/运行清单不足。 |
| P08 LemmaMiner | 中 | 自动提取 sublemmas，却不跨题复用或聚类。 |
| P09 RepoCoherence | 低-中 | 维护单 proof file，无 repo dependency evolution。 |
| P10 AgentEvalLean | **高** | 是强 agentic system baseline，但组件不可全部 ablate、budget protocol 仍需收紧。 |

## 33. One experiment this paper makes necessary

在同一冻结真实 failure set 上，以同一 base LLM 比较：full regeneration、raw REPL iterative rewrite、APOLLO block repair、typed local edit。统一最大 output tokens、compiler calls、solver suite、wall clock 和 parallelism；报告 paired solves、edit locality、proof length delta、tokens、compiler calls 与 failure type。再逐项 ablate locator、solver、recursive LLM 与 memory。

## 34. Questions or contradictions requiring cross-paper checking

1. 与 P0031 APRIL single-shot model 相比，APOLLO 的 gain 在同 tokens/compile calls 下是否保留？
2. 与 P0019 Mechanic 相比，何时直接 local repair 优于 self-contained subgoal extraction？
3. Table 5/6 的 all-problem 与 assisted-only budget 应怎样转成统一 cost curve？
4. README 与 v5 PDF 的 Goedel-V2 token/gain 差异对应哪个 commit/run？
5. Sorrifier/Assembler 是否能在不改变 theorem/header 的机器检查下单独替换？
6. APOLLO 在 real repository failures、version drift 和 human edits 上是否仍有效？
