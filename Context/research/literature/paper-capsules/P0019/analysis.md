# P0019 精读：Mechanic

## 个人评价

- **创新性：** Mechanic 把“informal decomposition”改成“formal decomposition”：保留已通过 Lean 的 proof spine，只把内层失败 block 替换成 `sorry`，再从 local tactic state 抽出 self-contained subgoal。
- **技术亮点：** Sorrifier 一次只处理 primary/innermost error，重新编译后再继续，避免 dependent-type cascading errors 把后续正确代码误删；subgoal 还经过 Lean syntax check 与 LLM semantic/counterexample check。
- **核心警告：** 论文只有 12 个 Putnam + 4 个 IMO 问题，主要比较来自他文报告，模型闭源、代码链接缺失、无重复试验。效率结果很吸引人，但无法从现有公开物独立复现，也不足以证明对常规 benchmark 或真实 repo errors 的泛化。

## 1. Citation and version

Ruichen Qiu et al. *Mechanic: Sorrifier-Driven Formal Decomposition Workflow for Automated Theorem Proving*. arXiv:2603.24465v1 [cs.CL], 25 March 2026. 本次读取 v1 PDF，SHA-256 `384d6a3e5389d43abe7d99e785cc692bb358c3ae2356547c9b720bd1708e0ebb`，22 页。

## 2. Publication status

PDF 标注 `Preprint. Under review.`，未声明 venue，记录为 arXiv preprint。来源：PDF p.1。

## 3. Problem definition

对复杂 theorem，模型先做 informal proof，再 formalize 并基于 Lean feedback 修数轮；若仍失败，Sorrifier 将最局部错误替换为 `sorry`，从每个 `sorry` 的 goal/context 抽出独立 subtheorem，递归证明并装回，直到 root proof 完成或 termination condition 触发。来源：Sections 3.1-3.2；Figures 1-3。

## 4. Why the problem matters

整篇重生成会丢弃大部分正确 reasoning；在同一长 context 中反复 patch 又会积累噪声并降低对剩余目标的注意力。formal decomposition 希望同时保留 verified prefix 与缩短每个 unresolved subproblem 的 context。来源：Abstract；Introduction；Figure 1。

## 5. Inputs and outputs

- **输入：** formal theorem、Reasoner 生成/Verifier 审核的 NL proof、Prover 的 failed Lean proof、Lean diagnostics/proof state。
- **中间输出：** sorried proof、relevant local hypotheses、self-contained subgoals、proof tree。
- **最终输出：** 由 `apply` 接回原位置的 verified Lean proof。

来源：Figure 3；Sections 3.2.2-3.2.4。

## 6. Formalization granularity

root granularity 是完整竞赛题 theorem；decomposition granularity 是 innermost `have`/`replace` proof body、`calc`/`choose` block 或 error-line suffix。每个 `sorry` 再成为 theorem-level local subproblem。来源：Appendix C.2 Algorithm 1。

## 7. Lean/Mathlib version

实验明确使用 Lean `4.26.0` 和 Kimina Lean server；Mathlib commit、Kimina-server revision、LeanDex index 与 Loogle snapshot 未报告。来源：Section 4 experiment settings。

## 8. Dataset construction

不构造训练集。评测选择 Putnam 2025 全 12 题和 IMO 2025 的 4 题；IMO P2 因 geometry/formalization 路线不同而排除。每题由 agent 实时产生 informal/formal proof tree。来源：Section 4；Appendix C.1。

## 9. Train/dev/test split

没有 train/dev split，也没有单独调参集。所有 report 都是 2025 competition problems；ablation 只用 Putnam A1-A4。论文未说明 prompts、Sorrifier rules、iteration counts 是否在相同题目上开发。来源：Section 4.2；Appendix C.1。

## 10. Contamination controls

论文引用 Gemini-3.1-Pro-Preview model card，称 knowledge cutoff 为 2025-01，早于 2025 contests；这降低直接记忆风险，但不能排除 post-cutoff fine-tuning、tool/retrieval leakage 或其他 models 的暴露。没有 theorem similarity/dedup audit。来源：Section 4；Appendix C.1。

## 11. Method

Mechanic 有三类 LLM role：Reasoner 产 NL proof 和抽相关 premises，Verifier 三次独立审查 informal proof并检查 formal/subgoal logic，Prover 生成和修 Lean。Lean toolkit 提供 verify/proof state 与 LeanDex/Loogle retrieval。Sorrifier 从 primary error 找最短 overlapping block：`have/replace` 只替 proof body，`calc/choose` 替整 block，block 外 error 则从 error position 截断并加 `sorry`；每改一次立即 recompile。来源：Sections 3.1-3.2；Appendix C.2。

## 12. Agent state, actions, observations and tools

- **state：** informal proof、current Lean code、proof tree、sorried locations 与 subgoal hierarchy。
- **actions：** generate/revise NL proof，formalize/repair，retrieve theorem，replace block with `sorry`，extract/validate/assemble subgoal。
- **observations：** compiler diagnostics、tactic state、Verifier natural-language critiques、retrieval results。
- **tools：** Kimina Lean server、LeanDex、Loogle、Sorrifier。

来源：Section 3.1。

## 13. Retrieval component

unknown identifier、version mismatch 等会触发 Lean theorem search；实验用 LeanDex 和 Loogle。论文未报告 query、top-$k$、recall、retrieval frequency 或 no-retrieval ablation，故无法量化 retrieval 对 solve/cost 的贡献。来源：Sections 3.1, 3.2.2, 4。

## 14. Verifier/compiler feedback

Formal Prove 最多 4 轮读取 Lean error 和 logical diagnosis；Sorrifier 在每个 primary edit 后 recompile，主动消除 cascading errors。抽取 subgoal 先 Lean syntax check，再让 Verifier 检查 context fidelity、counterexample 与 missing premises。来源：Sections 3.2.2-3.2.3；Appendix C.1-C.2。

## 15. Memory

有当前题的 proof tree、已验证 subgoals 与 surrounding proof spine；没有跨题 persistent patch memory、version-aware cache 或 reusable lemma store。

## 16. Search/planning

搜索是宽而浅的递归 decomposition tree。Informal stage 最多 16 rounds、每轮 3 verifier passes；formal stage 1 次生成 + 最多 4 次 repair；subgoal 可继续递归。若 child subgoal 与 parent 相同，视为无进展并返回 formal repair；达到 retry threshold 则终止。来源：Sections 3.2.1-3.2.4；Appendix C.1。

## 17. Reward or selection signal

Informal proof 只有三次 Verifier 均接受才通过；formal/subgoal 的 hard gate 是 Lean verification；logical subgoal 另受 Verifier counterexample critique。无 learned reward model、RL 或 candidate reranking score。

## 18. Baselines

Putnam：Hilbert、Seed-Prover 1.5、Axiom、Numina-Lean-Agent；IMO：Seed 与结构对照 Aristotle。Hilbert 用 Gemini-3.1-Pro + Goedel-Prover-32B 以贴近环境，其他 baseline 直接引用各自文档结果。不是统一模型/预算/Lean version 的 controlled comparison。来源：Section 4；Appendix C.1。

## 19. Metrics

solve/fail、wall-clock minutes、API dollar cost、proof lines、proof-tree lemmas/nodes。论文强调 parallelizable shallow tree，但不报告 critical-path utilization、token counts、compiler calls、GPU/CPU use、variance 或 statistical tests。

## 20. Main quantitative results

- Putnam 2025：11/12，A5 在预算内未完成；11 个 solved problems 平均 114 min、$18.5、656 lines、14 lemmas。
- 对相同 11 题，Seed avg 196 min/1161 lines/49 lemmas；Numina 165 min/$72.7/667 lines/17 lemmas；但这些来自不同系统报告。
- IMO selected P1/P3/P4/P5：Mechanic 363/137/178/110 min；Seed 990/300/480/60。难题 P1 时间约为 Seed 的三分之一，简单 P5 反而更慢。

来源：Tables 1-2, PDF p.8。

## 21. Ablations

Putnam A1-A4 上，with informal 的 cost 为 $4.21/$29.0/$19.51/$10.50，lemmas 1/20/9/10；without informal 为 $3.90/fail/$23.31/$20.47，lemmas 2/fail/11/41。模型替换中 Gemini 3.1 Pro 和 Claude 4.5 全解 A1-A4，DeepSeek 3.2、Seed 2 Pro、Kimi K2.5 仅解 A1。没有 Sorrifier、subgoal verifier、retrieval 或 recursion removal ablation。来源：Table 3。

## 22. Cost and compute

预算：Putnam 每题 $100，A5 $300；IMO 每题 $200。论文给 API cost 与 elapsed time，没有 token pricing snapshot、parallelism、hardware、rate limits、cache policy 或重复次数。闭源模型价格/版本漂移会直接影响结果。来源：Appendix C.1。

## 23. Failure taxonomy

local syntax/tactic error、unknown identifier、Lean version mismatch、logical proof-strategy error、cascading diagnostics、incorrect subgoal extraction、missing premises、self-reproducing subgoal/no progress、timeout。Appendix B.1 的 false inequality 例子展示：局部 `sorry` goal 本身不可证，应回退修整条 proof strategy，而不是递归到底。

## 24. Semantic-faithfulness evaluation

formal statement 固定，最终 proof 由 Lean 验证；subgoal faithful extraction 由 LLM Verifier 判断是否反映 local context、是否漏 premise、是否有反例。论文没有人工审计 subgoal equivalence，也没有报告 verifier false accept/reject，因此“clean self-contained context”仍是未量化 claim。

## 25. Code/data availability

PDF Appendix B 说实验 proofs 可在 GitHub repository 获取，但正文、arXiv metadata 和 inspected sources 未给具体 URL；未找到可冻结的 Mechanic code/proof release。Prompts 与 Sorrifier pseudocode 内嵌 PDF，但不足以重建完整系统。记为 code/data `unknown/not located`，而非公开可复现。

## 26. Reproduction difficulty

**很高。** 三个闭源 role models、server/retrieval revisions、代码、prompts execution layer、run traces 和 seeds 均不完整。最多可重实现 Sorrifier Algorithm 1，无法逐数复现 Tables 1-3。

## 27. Strongest contribution

明确区分 informal decomposition 与 formal decomposition，并用 iterative innermost-error patching 处理 cascading errors，保留 verified proof structure。

## 28. Strongest limitation

评测样本极小且系统比较不可控；论文最关键的 self-contained subcontext quality 没有 precision/recall 或人工等价审计。

## 29. Claims not supported by experiments

- “significant efficiency gains”没有 matched-model paired repeated trials 或 statistical uncertainty。
- “clean self-contained context”没有 subgoal extraction benchmark。
- shallow proof tree 导致效率只是合理解释，没有 controlled parallelism ablation。
- formal decomposition 优于 local repair/full restart 未在同一系统三臂比较。
- model scalability 只在 4 题上二元 solve/fail，不足以支持广泛 generality。

## 30. Direct implication for my project

P01 不能只声称“用 `sorry` 隔离失败块”；APOLLO 与 Mechanic 已占据该空间。更有价值的是明确什么时候选择 local edit、formal decomposition 或 restart，并用 observable boundary/state 做 router。P06 可把 extracted subgoal + surrounding verified spine 存为 replayable patch record，但必须评估 context sufficiency。

## 31. Possible reusable implementation

- innermost-primary-error Sorrifier；
- recompile-after-one-edit 策略；
- `sorry` tactic-state -> relevant-premise -> standalone theorem extractor；
- syntax + semantic two-stage subgoal validation；
- parent/child identity no-progress detector；
- proof-tree depth/width/cost instrumentation。

## 32. Novelty threat to each candidate project

| Project | Threat | Evidence and boundary |
|---|---:|---|
| P01 BoundaryPatch | **关键** | formal error localization、`sorry` decomposition 与 recursive repair 已有。剩余是 routing/typed edits/fixed-budget evidence。 |
| P02 Sketch2Lean-IR | 中 | informal proof 指导 formal proof，但无显式 IR schema。 |
| P03 LeanSpec-Critic | 低-中 | subgoal LLM verifier 涉及 logical soundness，但不评 statement alignment。 |
| P04 ProvableForm | 低 | statement 固定。 |
| P05 AdaRetrieve | 中 | 用 LeanDex/Loogle，却无 adaptive retrieval study。 |
| P06 PatchMem | **高** | local subgoal/reassembly 是 patch unit 前驱；无跨题 persistent memory。 |
| P07 DynAlignBench | 中 | 提供 real contest/cost metrics，但无 frozen release。 |
| P08 LemmaMiner | **中高** | 自动生成 auxiliary subtheorems；没有跨题 reuse/mining。 |
| P09 RepoCoherence | 低-中 | 长证明树但非 repo maintenance。 |
| P10 AgentEvalLean | 高 | 多角色、多工具、成本评测；缺严格 component/budget controls。 |

## 33. One experiment this paper makes necessary

建立冻结的 failed-proof corpus，按同一 base model 比较 full restart、same-context iterative repair、APOLLO local block repair、Mechanic self-contained decomposition。固定 tokens、compiler calls、retrieval calls 与 parallelism；人工标注每个 extracted subgoal 的 equivalence/context sufficiency，报告 success、critical-path time、tree width/depth、context length 与 cost。

## 34. Questions or contradictions requiring cross-paper checking

1. Mechanic 与 APOLLO 的 Sorrifier 在 cascading-error policy 上有何实际差异？
2. 何种 error/local-state 特征能预测 local repair、formal decomposition 或 restart 的最优选择？
3. subgoal relevant-hypothesis pruning 的 false-drop rate 是多少？
4. Table 3 的 Claude model 究竟是 Opus 还是 prose 所写 Sonnet？
5. 论文所称 GitHub proof repository 在哪里，是否包含 code、run traces 与 exact model prompts？
6. 在 APRIL real-error transfer set 上，Mechanic decomposition 是否仍比 single-shot repair 省 cost？
