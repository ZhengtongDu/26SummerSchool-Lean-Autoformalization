# P0009 精读：Process-Driven Autoformalization in Lean 4

## 个人评价

- **创新性：** 论文把“证明是否在第几步首次失败”转化成 verifier supervision，并用 verifier 过滤的数据继续改进 autoformalizer。它不是在线 repair agent，而是 compiler-guided data selection 与训练闭环。
- **技术亮点：** FormL4 同时保存 statement、proof、theorem environment 与自然语言版本；PSV 的 first-error labeling 比只看最终 compile/fail 的 OSV 更细；论文也明确承认 proof compilation 不能保证 NL/Lean 语义一致。
- **核心警告：** 主结果仍以 compilation rate 为主，semantic evaluation 只有小样本人评；官方仓库在审计 revision 仍未发布训练/评测代码和模型，且 README 与 PDF 的结果表不同。PDA 可作为 P01/P02 的 feedback baseline，不能作为 semantic faithfulness 的充分证据。

## 1. Citation and version

Jianqiao Lu et al. *Process-Driven Autoformalization in Lean 4*. arXiv:2406.01940v2 [cs.CL], 14 October 2024. 本次读取 v2 PDF，SHA-256 `1cfc906589df5afc7de61141cfd3e3ad5d4cdda659b60c41111a3b84bc0bdf10`，32 个 PDF 页面。来源：PDF p.1。

## 2. Publication status

PDF 每页页眉写 `Work in progress`，未声称同行评审 venue；应记录为 arXiv preprint，而不是已发表论文。来源：PDF pp.1-10。

## 3. Problem definition

给定自然语言 statement 与 proof，以及可编译的 Lean theorem environment，生成 Lean 4 statement/proof。论文的最终目标是 statement autoformalization；proof translation 只作为辅助上下文和 verifier probe，使编译器能在证明中暴露 statement 的类型或逻辑不一致。来源：Figure 1 caption；Sections 1, 3.2。

## 4. Why the problem matters

Lean 4 快速演进、现有 NL/Lean4 对齐语料不足，而只生成 statement 时，Lean 只能检查语法/类型，无法用 proof obligation 暴露更深错误。FormL4 试图同时解决训练数据、测试集和自动过程标注三项缺口。来源：Sections 1, 3。

## 5. Inputs and outputs

- **输入：** NL statement、逐步 NL proof、当前 theorem 的完整 imports/dependencies/premises。
- **autoformalizer 输出：** Lean theorem statement 与 proof。
- **compiler 输出：** error location、diagnostic、proof-state progression、最终 compile/fail。
- **verifier 输出：** 每一步正确概率/标签；随后用于筛选 fine-tuning records。

来源：Figure 1；Sections 3.3, 4.1-4.2；Appendix I.3。

## 6. Formalization granularity

单位是单个 theorem 的 statement + proof；不是 tactic-level interactive proving、文件级维护或 project-scale formalization。proof 不是独立评测目标，而是对 statement 的可证明性和编译轨迹提供更多观测。来源：Figure 1 caption；Section 3.2。

## 7. Lean/Mathlib version

论文固定了依赖 revisions，但没有给出明确的 `lean-toolchain` 版本号。Appendix I.3 Table 11 报 mathlib `3cecb82`、std `e5306c3b`、Qq `fd76083`、aesop `8be30c2`、ProofWidgets `fb65c47`、Cli `be8fa79`、importGraph `61a7918`；compiler interface 是 `leanprover-community/repl`。精确 Lean release 记为 `unknown`。

## 8. Dataset construction

1. 用改造后的 LeanDojo 提取 Mathlib4 完整 theorem statement、proof 与 environment。
2. Gemini-Pro-1.5 按“statement 翻译 -> tactic/lemma 解释 -> 独立自然语言 proof”分解提示进行 informalization。
3. 过滤 API 空输出、长度不足、`.mk` 自定义 lemma 等记录，并对部分明显错误做人工清理。
4. 四名 Lean 专家检查 60 例 statement informalization；平均通过率 0.72，Fleiss' kappa 0.373。

来源：Sections 3.1-3.3；Appendices C-F, O。

## 9. Train/dev/test split

Table 1 报 train 14,250、random test 950、basic test 970、real test 967，总计 17,137。Random 从 Mathlib pool 随机采样；Basic 来自各主题 `Basic.lean`，排除 train/random 后再抽样；Real 来自 Arithmo 的 NL question-answer，没有 gold Lean statement。论文未报告 validation split。来源：Section 3.1, Table 1；Appendix O.2。

## 10. Contamination controls

Basic 与 train/random 按集合排除，Real 来自不同 NL source；删除 262 个 `.mk` custom-lemma 记录和 35 个指定 Python 求解的 real items。未报告跨文件语义重复、与 Mistral/Gemini/GPT pretraining 的重合、近重复 theorem 或时间污染审计。人工验证覆盖 60 例，不等于全量清洗。来源：Sections 3.1, 3.3；Appendix O。

## 11. Method

PDA 先用 FormL4 SFT Mistral-v0.3-7B。对于生成结果，Lean 提供首次错误位置：PSV 将首次错误之前的 step 标为 correct、之后标为 incorrect；OSV 则把最终 compile/fail 标签广播到所有 step。随后用 verifier 选择输出继续训练 autoformalizer（VEA），再把增强 autoformalizer 产生的更高质量 compiler-labeled data 用于继续训练 verifier（PSV+/OSV+）。来源：Section 4；Equations for $L_{OSV}$ and $L_{PSV}$；Figure 1。

## 12. Agent state, actions, observations and tools

这不是在线 tool-using agent 实验。state 是固定输入和一次生成；action 是完整 theorem generation；Lean REPL 在离线数据生成/评估中给 diagnostic；verifier 预测用于筛选训练样本。没有执行时长期 state、typed edit、retry controller 或 planner。来源：Sections 4-5。

## 13. Retrieval component

模型推理没有 premise retrieval。每例随数据附带 theorem environment，目的在于可编译而不是检索；Real test 使用固定 miniF2F-style import environment。来源：Section 3.3；Appendix O.2。

## 14. Verifier/compiler feedback

核心 signal 是 Lean 的 first error location 和最终 compilation outcome。PSV 使用 step-wise labels；OSV 使用统一 outcome label。Figure 1 的 `coe_min` 例子中，statement 本身可接受，但附带 proof 暴露 type mismatch，因此该记录能被标为失败。来源：Figure 1；Section 4.1。

## 15. Memory

没有 episodic、patch、repository 或跨题 memory；所有知识保存在模型参数和当前 theorem environment 中。

## 16. Search/planning

没有 proof search tree。主表使用 greedy decoding；Appendix P 另以 temperature 0.7 生成 $n=20$ 个候选并计算 pass@$k$，但这属于 sampling evaluation，不是 compiler-guided online planning。

## 17. Reward or selection signal

训练基础是 language-model cross-entropy；PSV/OSV 学习 binary step labels。RFT 只保留 Lean 编译成功输出，VEA 使用 verifier 预测筛选，RFT+VEA 合并两种选择机制。没有 RL reward 或在线 policy update。来源：Sections 4.1-5.2。

## 18. Baselines

Table 4 包含 GPT-3.5/4-Turbo/4o、DeepSeek-Math、LLEMMA、InternLM-Math、Mistral-Instruct；内部比较为 baseline SFT、RFT、VEA、RFT+VEA，以及 OSV/PSV/OSV+/PSV+。缺少 matched-compute iterative compiler repair、semantic critic、statement-only versus statement+proof causal ablation。来源：Tables 4-5。

## 19. Metrics

- Greedy compile rate 与 unbiased pass@$k$。
- Verifier `MP1`、precision、recall。
- 人工 semantic-alignment score、Fleiss' kappa 和 ANOVA。

compile success 只证明输出 theorem/proof 在固定环境中 typechecks，不证明 NL/Lean faithful alignment。来源：Sections 5.1-5.3；Appendix P。

## 20. Main quantitative results

- Baseline SFT 的 greedy compile rate：Random 21.89、Basic 28.76、Real 23.72。
- RFT+VEA：Random 27.43、Basic 35.67、Real 26.87，为 Table 4 三个 split 最优。
- PSV+ 的 MP1：Basic 41.09、Random 33.31、Real 37.11；相应 precision/recall 为 82.21/87.26、81.32/85.74、83.22/81.33。
- 人评总均值 0.62；proof-valid 0.75 vs invalid 0.50；baseline 0.78 vs enhanced 0.80（后者差异未显著）；Real 仅 0.30。

来源：Tables 4-6, PDF pp.8-10。

## 21. Ablations

论文比较 OSV vs PSV、未增强 vs `+` 二次训练、RFT vs VEA vs combined，以及 5K vs full FormL4。Table 13 中 full training 的 Basic/Random/Real 为 28.87/21.47/5.34，5K 为 20.12/16.19/2.82。没有单独移除 compiler message、proof context、first-error label 或 theorem environment 的输入消融，因而无法隔离“type-stratum recovery”各来源贡献。

## 22. Cost and compute

8 x A100 40GB；full-parameter tuning，AdamW，autoformalizer global batch 128、LR $5\times10^{-6}$、2 epochs、max length 2048、3% warmup；verifier batch 512、LR $2\times10^{-6}$、1 epoch。greedy temperature 0，pass@$k$ temperature 0.7、每题 20 samples；重复 5 次并报约 $\pm0.1$ 的 95% CI。Lean 编译 1k 例约 10 分钟，LLM generation 约 1-2 分钟。总训练时长、能耗和 dollar cost 未报告。来源：Appendix I, P。

## 23. Failure taxonomy

论文把错误主要当作 first compiler error 之后的 incorrect suffix，但没有发布模型输出的细粒度 failure taxonomy。可见类别包括 syntax/type mismatch、missing/invalid proof steps、environment dependency failure、statement/proof logical inconsistency，以及 NL/Lean semantic drift。Real split 低人评分说明 compilation 与 faithfulness 的差距最突出。

## 24. Semantic-faithfulness evaluation

四名专家对 60 个 autoformalizer outputs 做 post-hoc cross-evaluation；all statements 单独可编译，其中 30 个 statement+proof 可编译、30 个不可编译。Proof validity 与人评显著相关（$p=0.002992$），dataset split 也显著（$p=0.000002$）；enhanced vs baseline 0.80 vs 0.78 不显著。该结果说明 proof feedback 是有用 proxy，却没有证明 verifier 可替代 human semantics。来源：Section 5.3, Table 6。

## 25. Code/data availability

官方仓库 `rookie-joe/PDA` 审计 revision `7f65d2c27e79239d754e08af2de84a4cea58acc7`。FormL4 JSON、raw extraction、informalization scripts 和人评 annotations 可用；`Automatic-Lean4-Compilation` 与 `Training-Scripts` 在树中只有占位/外链，README 仍写“will release” autoformalizer/verifier code and weights。仓库 API 未识别 license，但 README 声称 CC BY 4.0；应视为 license metadata 不一致。

## 26. Reproduction difficulty

**高。** 数据与部分环境 revisions 清楚，但精确 Lean toolchain、训练/评测实现、checkpoint、完整 model/API snapshot 和 seeds 缺失；README 与 PDF 主结果数值还不一致。可复现 dataset construction slice，不能从公开物完整重现 Tables 4-6。

## 27. Strongest contribution

把 proof-augmented compilation trace 转成可训练的 process labels，并明确展示 first-error supervision 比最终 outcome broadcasting 更有信息量。

## 28. Strongest limitation

“可编译”仍是主要 success criterion，且 proof 是由同一 informalization pipeline 产生的 auxiliary context；它可能帮助发现 statement 错误，也可能引入独立 proof noise。小规模人评无法证明 end-to-end semantic faithfulness。

## 29. Claims not supported by experiments

- “semantic aspects” 的改善没有由大规模独立 human test 支撑。
- RFT+VEA 的协同优势不能说明 verifier 捕获的是语义，而非 compiler-correlated surface features。
- “less filtered training data” 没有 matched-token/matched-compute learning curve。
- 持续 mutual improvement 只展示一轮 `+` 训练，没有多轮稳定性或 collapse analysis。
- 开源声明强于实际仓库：核心训练/评测代码和权重尚缺。

## 30. Direct implication for my project

P01/P02 应把 compiler error boundary、proof state、statement/proof views 纳入训练与评测；但必须把 compilation、formal correctness、NL semantic faithfulness 分开报告。PDA 直接威胁“首次使用 compiler process signal”这类 novelty claim，却没有 typed local repair 或 representation-level boundary modeling。

## 31. Possible reusable implementation

- FormL4 的 `(NL statement, NL proof, theorem environment, Lean statement, Lean proof)` schema；
- first-error step labeling；
- RFT、verifier filtering 与 combined selection 三路基线；
- frozen library revision table；
- proof-valid/invalid 分层的人评抽样协议。

## 32. Novelty threat to each candidate project

| Project | Threat | Evidence and boundary |
|---|---:|---|
| P01 BoundaryPatch | **高** | 已用 first compiler error 做 process supervision；但 action 是完整 generation/过滤，不是 typed local edit 或在线 repair。 |
| P02 Sketch2Lean-IR | **中高** | 已同时利用 NL proof 与 theorem statement；没有显式 IR 或 boundary state representation。 |
| P03 LeanSpec-Critic | 中 | PSV 是 compiler-correlated verifier；人评显示语义仍未解决。 |
| P04 ProvableForm | 中 | 证明上下文用于筛 statement，但不生成/选择多个 faithful statements。 |
| P05 AdaRetrieve | 低 | 无 proof-time retrieval。 |
| P06 PatchMem | 低-中 | 有 error/process labels，无 patch replay memory。 |
| P07 DynAlignBench | 中 | FormL4 split 和人评协议是 benchmark 先例，但 release/revision audit 不完整。 |
| P08 LemmaMiner | 低 | 不挖掘 reusable lemmas。 |
| P09 RepoCoherence | 低 | 单 theorem 固定环境。 |
| P10 AgentEvalLean | 中 | 提供 non-agent feedback baseline，缺在线 agent component ablation。 |

## 33. One experiment this paper makes necessary

冻结同一 base model、生成 token、compiler calls 和训练 examples，比较 statement-only SFT、statement+proof SFT、OSV、PSV、RFT、VEA、RFT+VEA；在独立自然错误和人工 faithfulness test 上同时报告 compile rate、boundary localization、semantic correctness 与 cost。只有这样才能量化 gain 中有多少来自 proof context、有多少来自 first-error label。

## 34. Questions or contradictions requiring cross-paper checking

1. 与 P0031 APRIL 相比，PDA 的 first-error suffix label 是否弱于 explicit `(diagnostic, local state, corrected proof)` supervision？
2. 与 P0035/P0036 相比，proof-valid 作为 semantic proxy 能覆盖哪些 signal-coverage cells？
3. README 与 v2 PDF 的 autoformalizer/verifier results 为何不同，哪个对应论文 checkpoint？
4. 精确 Lean toolchain 是什么，Table 11 的 revisions 能否从零构建？
5. FormL4 的 proof translation noise 会帮助还是伤害 boundary localization？
6. 多轮 mutual improvement 是否出现 verifier overfitting 或 selection collapse？
