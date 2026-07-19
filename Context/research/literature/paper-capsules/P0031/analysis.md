# P0031 精读：Learning to Repair Lean Proofs from Compiler Feedback

## 个人评价

- **创新性：** 论文真正的新意是把 Lean 编译失败显式改写成监督学习任务，而不是再提出一个推理时 retry/search 外壳。APRIL 将失败证明、错误位置、局部目标、诊断文本与已验证修复对齐，能直接服务 repair model 或后续 Agent。
- **技术亮点：** 按原 theorem 分组切分、四类可控 mutation、单次修复协议，以及 Appendix D 对失败数据合成路线的负面结果，都很有复用价值。
- **核心警告：** 发布物存在不可忽略的版本漂移：PDF Table 4 报 260,125 条，当前 Hugging Face 固定 revision 只有 258,103 条；PDF 首页、arXiv 作者元数据和 workshop 年份也互相冲突。论文只评估 synthetic mutation 的 single-shot compile success，不能据此推出真实交互式 proof repair 的泛化能力。

## 1. Citation and version

- 论文：*Learning to Repair Lean Proofs from Compiler Feedback*，arXiv:2602.02990v2，PDF 标注 2026-03-13。
- PDF 首页作者为 Yiran Wang、Simon Chess、Daniel Lee、Siyuan Ge、Ajit Mallavarapu、Jarod Alper、Vasily Ilin；arXiv v2 元数据把第一作者列为 Evan Wang；Hugging Face 数据卡又写 Yiran Wang，并遗漏 Jarod Alper。作者名应在正式引用前向作者确认。
- 本次读取的是 arXiv v2 PDF，SHA-256 `6142024ed31d50ae201acbf613d9fc49bb7bdfab0eb86953f3d4330797a53e9f`，18 个 PDF 页面。来源：PDF p.1；arXiv submission history（访问 2026-07-16）。

## 2. Publication status

- PDF 页眉写 “Published as a workshop paper at VerifAI - ICLR 2025”，但 arXiv 当前 Journal reference 写 “ICLR VerifAI Workshop, 2026”。因此可确认的是 workshop paper，年份元数据冲突，不能无条件沿用 PDF 的 2025。
- Deep Research 将其标为普通 arXiv preprint 不完整；更准确的状态是“workshop paper，年份待消歧”。来源：PDF p.1；arXiv v2 metadata。

## 3. Problem definition

给定一个无法编译的 Lean 证明、Lean error message、错误行附近的 local proof state，模型需要一次性输出：（a）可以在相同环境编译的修复证明；（b）可选的自然语言错误解释与修复建议。论文把它定义为 supervised proof repair，而不是 theorem-level proving/search。来源：Sections 1, 3.1, 3.2；Figure 1；Figure 4 in Appendix B。

## 4. Why the problem matters

公开 Lean 语料主要保留最终正确证明，而真实 proof engineering 是不断读取 compiler diagnostics 并修正的过程。缺少失败轨迹意味着模型很少被直接监督如何解释错误、定位修改和沟通修复理由。来源：Section 1, pp.1-3。

## 5. Inputs and outputs

- **输入：** failing proof、error line、Lean error message、local goal/proof state；theorem mutation 的解释数据生成还使用 intended/substituted theorem metadata。
- **输出：** natural-language explanation、fix suggestion、完整 corrected proof。
- 训练模板要求先显式诊断再生成 code；测试成功条件是输出 proof 在固定 Lean 环境下编译。来源：Sections 3.1-3.2；Figure 4, Appendix B, p.13；Appendix C。

## 6. Formalization granularity

粒度是完整 theorem 的 proof body repair，但 mutation 可以是 theorem identifier、1-3 个 tactic、单行或 proof suffix 多行。它不生成或修复自然语言对应的 formal statement，也不评估 statement semantics。来源：Section 3.1；Figure 2, p.5。

## 7. Lean/Mathlib version

- Lean 明确固定为 `4.22.0-rc4`，source proofs、mutations 和测试 repair 均在此环境验证。
- Mathlib commit、Lean-Interact revision、LeanExplore index revision均未说明，记为 `unknown`。来源：Sections 3.1, 4.1, 5。

## 8. Dataset construction

1. 从 Herald、Lean Workbook、NuminaMath-Lean 收集并在 Lean 4.22.0-rc4 下重新编译正确证明，得到 39,492 个唯一 theorem。
2. 生成 theorem mutation（LeanExplore 最多 5 个语义近邻后替换一个 occurrence）、tactic mutation（同角色 tactic class 内替换 1-3 处）、line mutation、multi-line suffix mutation。
3. 只保留真正触发 compiler error 的 mutation，并保存 error location、message、local state。
4. DeepSeek-V3-0324 为所有错误生成 explanation/fix suggestion，同时负责 line/multi-line 的候选错误生成。

来源：Sections 3.1, 4.1；Figures 1-3；Appendix C；Appendix E。

## 9. Train/dev/test split

- PDF Table 4：249,027 train、9,263 validation、1,835 test，共 260,125 erroneous proofs；test 按 tactic 398、line 200、theorem 1,093、multi-line 144。
- 切分单位是 original theorem，而非 mutation；同一 theorem 的所有变体只进入一个 split。按 source dataset 与 proof length 分层，并维持 mutation 比例。
- 原 theorem 数为 38,292/1,000/200；source 分布见 Appendix A Tables 5-6。
- 当前 Hugging Face revision 与 PDF 不一致：249,005/9,263/1,835，共 258,103；最大差异是 multi-line 22,786，而 PDF 为 24,786。来源：Section 4.2；Appendix A, Tables 4-6, p.13；HF dataset card revision `4e307527...`。

## 10. Contamination controls

- theorem-level grouped split 防止同一 correct proof 的 mutations 跨 split；所有 theorem declaration 重命名为 `lean_problem`，降低 identifier memorization。
- 分层保持 source 和 length 分布。
- 未报告跨 source 的语义/重复 theorem 去重、与 base model pretraining 的时间污染、LeanExplore 邻居跨 split 泄漏审计、自然语言 explanation generator 与 test 的隔离。
- 因测试也是同一合成机制产生，控制了 exact-proof leakage，却没有控制 synthetic-generator signature。来源：Section 4.2。

## 11. Method

使用统一 LoRA SFT pipeline 微调 Qwen3-4B-Instruct-2507、Kimina-Prover-Distill-8B 和 Goedel-Prover-V2-8B。输入是 compiler feedback、local state 与 failing proof；目标是 diagnosis/fix/correct proof。LoRA rank 32，覆盖 attention 与 MLP projections；AdamW，LR $10^{-4}$，cosine decay，最大 15,000 steps，序列长度 2,048。来源：Section 3.2；Appendix B, Table 7, p.14。

## 12. Agent state, actions, observations and tools

这不是运行时 Agent 实验。

- **state/observation：** 一次静态 prompt 中的 failing proof、error line/message、local proof state。
- **action：** 输出一次完整 replacement proof；没有 typed edit action 或 tool action。
- **tools：** 数据构造使用 Lean compiler、Lean-Interact、LeanExplore；推理评估不允许搜索、迭代或重复 compiler calls。
- **stopping：** 单次输出后编译一次判定。来源：Sections 3.1, 5。

## 13. Retrieval component

LeanExplore 只在 theorem-mutation 数据生成阶段检索相似 declaration，最多取 5 个近邻后采样替换；模型训练/测试时没有 premise retrieval。故这篇论文不能作为 adaptive retrieval 的直接 baseline。来源：Section 3.1；Appendix E。

## 14. Verifier/compiler feedback

Lean 真实产生 error message、source location 与 local goal state，这些被直接输入模型。成功信号是修复后的 proof 在 Lean 4.22.0-rc4 下编译。论文没有把编译器作为多轮交互工具。来源：Sections 3.1, 5。

## 15. Memory

没有 episodic、persistent、retrieval 或 patch memory；各 test case 独立。APRIL 可成为未来 verified patch memory 的原始数据，但论文没有验证 replayability。

## 16. Search/planning

测试严格 single-shot，无 tree search、best-of-$k$、retry 或 repair loop。训练 target 鼓励先输出 diagnosis，但论文没有证明这段自然语言是忠实 planning trace。来源：Section 5.1；Table 2 caption。

## 17. Reward or selection signal

- 训练是 token-level SFT；checkpoint 以最低 validation loss 选择，early stopping patience 5 次 evaluation（1,250 steps）。
- 数据 retention 与测试 success 使用 Lean compile/fail。
- 无 RL、reward model 或候选 reranking。来源：Section 3.2；Appendix B, Table 7。

## 18. Baselines

- Qwen3-4B-Instruct-2507 base（1.1% overall）。
- Goedel-Prover-V2-8B/32B、Kimina-Prover-1.7B/8B，在相同 single-shot repair protocol 下评估。
- 微调 Goedel-8B、Kimina-8B、Qwen3-4B。
- error-type-specific training 与 joint training；with-explanation 与 repair-only training。
- 缺少 cheap local-edit heuristic、iterative same-model repair、no-feedback ablation、自然人错误数据 baseline。来源：Section 5；Tables 2-3。

## 19. Metrics

主指标是 single-shot proof repair accuracy / pass@1：输出在 Lean 4.22.0-rc4 下成功编译的比例。按四类 mutation 分解。没有 token cost、compile-call cost、wall clock、edit distance、semantic intent preservation、explanation correctness 或 paired confidence interval。来源：Section 5。

## 20. Main quantitative results

- Qwen3-4B：1.1% -> 27.4%；tactic 39.7%、line 16.0%、theorem 26.8%、multi-line 13.2%。
- Finetuned Goedel-8B 34.6%，finetuned Kimina-8B 31.9%；均高于 Goedel-V2-32B single-shot baseline 26.8%。
- repair-only Qwen 的 overall pass@1 从 joint explanation setting 的 27.4% 提升到 31.2%。
- 论文另做小规模 downstream demo：DeepSeek 在 base-Qwen explanation 辅助下 4%，在 explanation-trained Qwen 辅助下 29%；样本量、方差和完整 protocol 未说明。

来源：Section 5.1, Table 2, p.8；Section 5.3, Table 3, p.9。

## 21. Ablations

- **Joint vs error-specific training：** 论文声称 joint training 只有 modest degradation，但 Table 2 caption 说括号应为 specialized 数值，渲染表中没有显示括号值，无法完整核对该结论。
- **Explanation supervision：** Goedel overall 36.7% -> 34.6%，Kimina 36.9% -> 31.9%；自然语言监督稳定降低 repair accuracy。
- 没有 compiler message/local state/no-state 的输入消融，也没有 synthetic source、LoRA rank、training size 或 real-error transfer 消融。来源：Sections 5.2-5.3；Tables 2-3。

## 22. Cost and compute

- NVIDIA L40S 与 H200，bf16，FlashAttention-2（不可用时 SDPA）；GPU 数量、总时长、能耗和 dollar cost 未说明。
- effective batch 8，max length 2,048，最多 15k steps；每 250 steps eval/checkpoint。
- 推理 decoding temperature、max new tokens、sampling/retry policy、每模型实际 wall clock 未说明。来源：Section 3.2；Appendix B, Table 7。

## 23. Failure taxonomy

- 受控错误：theorem substitution 59.5%、tactic substitution、single-line model completion、multi-line suffix completion。
- Appendix D 报告失败的数据合成路线：直接要求“interesting error”多样性低；NL round-trip 过度改写；Rocq/Lean3 round-trip 不真实或仍编译；common-pitfall prompt 不受控；随机连续多行 redaction 忽略后续代码；Kimina->Goedel pipeline 倾向重写而非 repair。
- 论文没有对模型输出失败再做语义 taxonomy，例如错误循环、无效 edit、改变 theorem、compile timeout。来源：Section 4.1；Appendix D, pp.16-17。

## 24. Semantic-faithfulness evaluation

没有。compile success 证明输出 inhabits 原 formal theorem type，因此在 statement 固定的意义下保证 formal correctness；但没有评估是否保持原 proof sketch、修改是否最小、explanation 是否与真实 causality 对齐。自然语言解释由看过 correct proof/mutation metadata 的 DeepSeek 合成，可能泄漏修复答案。来源：Sections 3.1, 5.3；Appendix C。

## 25. Code/data availability

- 数据公开：`https://huggingface.co/datasets/uw-math-ai/APRIL`，访问 2026-07-16，revision `4e3075279b4aedfb28fe435d08a8caf76272586d`，Apache-2.0，未 gated。
- 模型公开：`gAPRIL-w-exp` revision `cef473fe...` 与 `gAPRIL-wo-exp` revision `b3efe523...`，二者 model card 都标为 Goedel-Prover-V2-8B。论文 headline 的 finetuned Qwen3-4B 权重未在这些链接中出现。
- 独立训练/评估代码仓库：论文与 arXiv 页面均未给出，记为 `unknown`。
- supplement：PDF appendices 内嵌；没有单独 supplement revision。

## 26. Reproduction difficulty

**中高。** 数据和两个 Goedel weights 可下载，Lean version 与主要 SFT 参数明确；但 published dataset 与 PDF 数量不一致、Qwen headline checkpoint/代码缺失、Mathlib/LeanInteract/LeanExplore revision 缺失、推理设置和 random seeds 未报告。复现前必须先冻结一个数据 revision，并重新生成 Table 4 audit。

## 27. Strongest contribution

APRIL 把 compiler diagnostics 变成大规模、结构化、可训练的修复监督，并提供比单纯 correct-proof corpus 更直接的 error-conditioned learning signal。最有长期价值的是数据 schema 与 theorem-level split，而不是单一 27.4% 数字。

## 28. Strongest limitation

所有测试错误都来自与训练同构的 synthetic mutations，且没有 human/agent-generated real failure 外部测试。论文无法证明在真实迭代证明中，模型会定位局部错误而非记住 mutation generator 的模式。

## 29. Claims not supported by experiments

- “适合 agentic provers”只由 single-shot synthetic repair 间接支持，没有放入 Agent loop 测 theorem-level success/cost。
- “feedback-conditioned reasoning”没有独立度量；explanation correctness 未经人评或 causal faithfulness 检验。
- 4B 超过 32B 只成立于本文 single-shot repair interface，不代表 end-to-end proving 更强。
- explanation 的 downstream 29% demo 缺少样本量、统计不确定性与同预算对照。
- “joint training generalizes across categories”因 Table 2 缺失 caption 所说的括号 specialized values，证据呈现不完整。

## 30. Direct implication for my project

对 LeanSpec-MVCL-Retrieval 最直接的价值是把 APRIL 作为 error-conditioned retrieval/representation 数据：用 `error + local state` 检索 verified repair、相关 theorem 或 patch template。它不与 AAAI 主线的 multi-view mathematical retrieval 构成直接重复，但能提供 P01/P06 的训练和 hard-negative 资源。必须先解决数据 revision drift，且不得把 synthetic test 当作真实 Agent 成效。

## 31. Possible reusable implementation

- theorem-level grouped splitter 与 canonical theorem renaming；
- compiler error/local-state extractor schema；
- theorem/tactic/line/multi-line mutation generators；
- `(precondition, failing proof, diagnostic, corrected proof)` patch record；
- Appendix D 负面生成方法列表，可直接转为数据质量 rejection tests。

## 32. Novelty threat to each candidate project

| Project | Threat | Evidence and boundary |
|---|---|---|
| P01 BoundaryPatch | **高** | 已证明 feedback-conditioned repair supervision 有效；但 action 仍是全文 proof generation，不是 typed local edit，也无固定预算 iterative comparison。P01 必须把 novelty 锁在 edit representation、locality 与 cost。 |
| P02 Sketch2Lean-IR | 低 | 不研究 statement/sketch IR 或 elaboration boundary。 |
| P03 LeanSpec-Critic | 低 | statement 固定，无 compile-success theorem drift 检测。 |
| P04 ProvableForm | 低 | 不生成或选择多个 faithful statement。 |
| P05 AdaRetrieve | 低-中 | LeanExplore 只用于合成 theorem mutations，不是 proof-time adaptive retrieval；可复用其 error data。 |
| P06 PatchMem | **中高** | APRIL 已提供 paired repair records，是 patch memory 的直接数据前驱；但没有 memory abstraction、replay、跨题/跨版本复用。 |
| P07 DynAlignBench | 中 | theorem-level split 与 error-type metrics 是 benchmark 先例；数据发布漂移反而强化 frozen revision/audit 的必要性。 |
| P08 LemmaMiner | 低 | 不聚类 repeated failures 或提出 reusable lemma。 |
| P09 RepoCoherence | 低 | 单 theorem、固定环境，无 repo maintenance。 |
| P10 AgentEvalLean | 中 | 提供 single-shot minimal baseline 与 explanation ablation；没有 same-model Agent component causal study。 |

## 33. One experiment this paper makes necessary

在一个冻结的真实失败集（真实 Agent trajectories 或 human edit history）上，用同一 base model 比较：（a）single-shot APRIL model；（b）compiler-feedback iterative full rewrite；（c）typed local edit；（d）cheap deterministic repair。固定 output tokens、最多 compiler calls、temperature 和 wall clock，报告 pass rate、paired solve set、edit locality、cost，并单独训练/测试 synthetic-to-real transfer。这是 P01/P06 的 launch gate。

## 34. Questions or contradictions requiring cross-paper checking

1. PDF 的 Yiran Wang / ICLR 2025 与 arXiv 的 Evan Wang / ICLR VerifAI 2026 哪个是正式记录？
2. PDF 260,125 与 HF 258,103 的 2,022 条差异来自什么过滤或发布错误？特别是 multi-line 少 2,000 条。
3. APOLLO/Mechanic 的 iterative repair 在相同 base model、token 和 compile-call budget 下是否仍优于 APRIL single-shot？
4. APRIL 对 real failed trajectories（而非 controlled mutation）的 transfer 有多大？
5. compiler message、local proof state、failing code 各自的边际贡献是多少？
6. explanations 是否真的帮助 tool-using Agent，还是只是泄漏 correct-proof information？

