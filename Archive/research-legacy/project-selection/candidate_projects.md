## 十个候选课题与评分排序

**对应结构：十个候选课题卡；评分、排序和淘汰建议**

下面十个候选课题满足你要求的覆盖约束：至少 3 个 autoformalization/semantic alignment，至少 2 个 retrieval/memory，至少 2 个 compiler feedback/repair，至少 1 个 benchmark/evaluation，至少 1 个 library growth/maintenance；同时至少 2 个可在 72 小时内出结果，至少 3 个主要依赖 API + Lean compilation 而非大规模训练，且至少 2 个能显著复用 LeanSpec，至少 2 个即使不复用 LeanSpec 也有独立价值。fileciteturn0file0

### 候选课题总览

| ID | 标题 | 一句话 paper pitch | 类型 | LeanSpec 复用 | 72h 可行性 | 8–10 周成文性 | 并发碰撞 |
|---|---|---|---|---|---|---|---|
| P01 | BoundaryPatch | 用 typed local edit 而不是全文重写，跨过 parser/elaborator 边界修复 formalization/proof | repair/feedback | 可选 | 高 | 高 | 中高 |
| P02 | Sketch2Lean-IR | 先生成 typed sketch / TSyntax / metavariable skeleton，再 elaboration 与 hole filling | autoformalization/representation | 中 | 中 | 高 | 中 |
| P03 | LeanSpec-Critic | 用 LeanSpec 检测 compile-success but theorem-drift 的 formalization | semantic alignment | 高 | 高 | 中 | 高 |
| P04 | ProvableForm | 在多个 faithful formalization 中选择最适合固定 prover 的 statement | autoformalization + retrieval | 高 | 中 | 高 | 中 |
| P05 | AdaRetrieve | 用 verifier state 决定是否检索、检索什么、何时停止 | retrieval/agent | 高 | 高 | 高 | 中 |
| P06 | PatchMem | 从成功 repair 中构造可 replay 的 verified patch memory | memory/repair | 高 | 高 | 高 | 中 |
| P07 | DynAlignBench | 构建 time-split、repo-aware、带 semantic audit 与成本日志的统一评测 | benchmark/eval science | 低 | 很高 | 很高 | 低 |
| P08 | LemmaMiner | 从重复失败状态聚类中发现 missing lemmas 并验证复用价值 | library growth/discovery | 中 | 中低 | 高 | 中 |
| P09 | RepoCoherence | 在教材/项目级形式化中管理 imports、命名、重构与 API coherence | maintenance/agent | 低 | 中低 | 中 | 高 |
| P10 | AgentEvalLean | 固定基模与预算，测量 planning/memory/retrieval/reviewer/parallel 的因果贡献 | agent science | 低 | 很高 | 很高 | 低 |

### 十个课题卡

**P01 BoundaryPatch**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** BoundaryPatch；**Pitch**：将 NL→Lean 或 Lean proof 失败转成结构化错误状态，做局部 typed edit 而非全文重写；**RQ**：是否能在固定预算下显著提高 elaboration/repair success，并减少 compile calls；**Hypothesis**：error-conditioned local edit 比 full regeneration 更样本高效；**Gap**：现有 repair 多利用反馈，但少有表示层—反馈层的局部编辑比较。citeturn30academia0turn30academia1turn24academia2turn22academia0 |
| 6–10 | **最近工作** APRIL、APOLLO、Mechanic、PDA、Surface Sensitivity；**差异**：这篇把 repair 统一为 typed local edit action，不只做 retry/splitting；**为何 Lean**：Lean 的 elaborator/error taxonomy 可精确定位编辑面；**非 Agent baseline**：single-shot regenerate + compile retry；**LeanSpec**：可做 error-conditioned retrieval/reranking，但不是必须。 |
| 11–18 | **数据** ProofNet#/FormL4/APRIL + miniF2F paraphrase；**公开性**：大体公开，具体版本逐仓核验；**方法**：error parser → edit span locator → TSyntax/AST patch → re-elab；**observation/action**：obs=source, error, proof state；act=insert/replace/import/query；**baselines**：retry、APOLLO-style repair、Mechanic-style decomposition；**metrics**：elab success、time-to-valid、compile/tool calls、faithfulness；**cost-normalized**：固定 tokens/compile budgets；**ablation**：local edit vs full rewrite；typed vs text patch；with vs without retrieval。 |
| 19–25 | **72h smoke**：在 200–500 个 error cases 上实现 3 类局部 edit；**Go**：相对 full rewrite +8pp 有效增益或同成功率 -20% compile calls；**No-go**：<3pp 增益且成本更高；**2 周版**：statement repair + proof repair 双任务；**8–10 周版**：representation study + ablation + cross-domain；**失败模式**：定位错 span、patch 引入语义漂移；**负结果价值**：证明 compile boundary 更适合 regenerate 而非 edit；**成本**：API+Lean 编译中等。 |
| 26–30 | **依赖**：Lean parser/error extractor、patch executor；**碰撞风险**：与 APOLLO/APRIL/Mechanic 相邻；**最可能拒稿理由**：只是工程 repair；**killer experiment**：同基模预算下，在跨 benchmark 上 consistently 降低 compile cost；**推荐 framing**：“Compiler-Boundary Local Editing for Lean Repair”。 |

**P02 Sketch2Lean-IR**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** Sketch2Lean-IR；**Pitch**：先生成受限 typed sketch，再由 elaborator 与 repair 补全；**RQ**：结构化中间表示能否系统降低 compile-boundary failure；**Hypothesis**：TSyntax / metavariable sketch 比 raw Lean text 更适合局部修复与 programmatic validation；**Gap**：表示层比较几乎没有系统论文。citeturn21academia0turn22academia0turn16academia2turn20academia2 |
| 6–10 | **最近工作** PDA、Surface Sensitivity、DSLean、PDA、M2F；**差异**：关注 representation 本身，而非系统大 pipeline；**为何 Lean**：elaborator、metavariable、TSyntax 是天然试验台；**非 Agent baseline**：raw text formalizer；**LeanSpec**：可做 sketch encoder 或 retrieval guidance。 |
| 11–18 | **数据** ProofNet#/Lean-GAP/Lean Workbook；**方法**：NL→DSL/sketch→Lean elaboration→hole repair；**action**：fill-hole、declare variable、insert import、refine type；**baselines**：text-only, grammar-constrained text；**metrics**：parse, elaboration, compile-conditional faithfulness, edit distance to valid；**cost**：同模型下固定 samples；**ablation**：raw text vs Syntax/TSyntax vs typed sketch vs Expr-light。 |
| 19–25 | **72h smoke**：先做 theorem statement skeleton；**Go**：elab success +8pp 且 compile-conditioned faithfulness 不降 >2pp；**2 周版**：statement only；**8–10 周版**：statement + local proof sketch；**失败模式**：问题只是从 parser 移到 elaborator；**负结果价值**：说明表示重构不足以解决 boundary failures。 |
| 26–30 | **依赖**：TSyntax serializer、hole language；**碰撞风险**：中等；**拒稿理由**：representation trick without science；**killer experiment**：同一数据、同一 base model 下对 error taxonomy 的系统转移分析；**framing**：“Representation Matters at the Compile Boundary”。 |

**P03 LeanSpec-Critic**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** LeanSpec-Critic；**Pitch**：检测“能编译但不忠实”的 statement formalization；**RQ**：LeanSpec 是否优于现有 judge/aligner；**Hypothesis**：多视图检索表征能改进 drift detection；**Gap**：faithfulness 仍是难点，但赛道已拥挤。citeturn21academia2turn31academia0turn31academia1turn31academia2 |
| 6–10 | **最近工作** FormalAlign、ProofBridge、Faithfulness Gap、Signal-Coverage、Surface Sensitivity；**差异**：用你已有对齐资产而非 probes/joint proof embeddings；**为何 Lean**：formal statement equivalence 可部分转化为可验证任务；**非 Agent baseline**：LLM judge / FormalAlign；**LeanSpec**：核心。 |
| 11–18 | **数据** ProofNet#/Lean-GAP + synthetic drift；**方法**：candidate vs NL pair scoring + optional bidirectional retrieval；**metrics**：drift detection AUROC、false positive、reranking gain；**ablation**：去掉 formal view / 去掉 hard negatives；**cost**：低。 |
| 19–25 | **72h smoke**：构造 500–1000 个 drift examples；**Go**：较 LLM judge / FormalAlign 提升显著且能改善 downstream choice；**No-go**：只提升 judge 分数不改变 pipeline；**2 周版**：critic-only；**8–10 周版**：critic 进入 autoformalization decoding。 |
| 26–30 | **依赖**：drift dataset；**碰撞风险**：高；**拒稿理由**：过于接近已有 faithfulness/judge 工作；**killer experiment**：critic 改善 downstream proving 而非仅 judge；**framing**：仅适合作为子模块，不建议单独主推。 |

**P04 ProvableForm**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** ProvableForm；**Pitch**：在多个 faithful formalization 中，选择最适合某个固定 prover/automation 的版本；**RQ**：faithful formalization 的 prover-friendliness 是否可系统建模；**Hypothesis**：不同等价表述的 downstream proofability 差异可被预测；**Gap**：现有工作多优化 compile/faithfulness，较少优化 downstream proving。citeturn29academia0turn31academia1turn21academia2 |
| 6–10 | **最近工作** FormalAlign、Faithfulness Gap、Construction-Verification、LeanSearch v2、ProofBridge；**差异**：把 final objective 移到 theorem-proving success；**为何 Lean**：同一语义可有多 formalization，proofability 可机械测量；**非 Agent baseline**：compile-only or shortest-form selection；**LeanSpec**：很适合做 reranker/predictor。 |
| 11–18 | **数据** ProofNet/Lean-GAP/Lean Workbook 生成多候选 statement；**方法**：candidate generation + faithfulness filter + proofability predictor；**baselines**：random、compile-only、LLM judge；**metrics**：under fixed prover 的 solve rate、cost-normalized gain；**ablation**：只看 faithfulness vs faithfulness+proofability。 |
| 19–25 | **72h smoke**：先在 200 题上做 reranking；**Go**：固定 prover 下 +5pp 或同成功率 -20% search cost；**2 周版**：statement-only；**8–10 周版**：跨 prover 泛化；**失败模式**：候选间差异太小；**负结果价值**：说明多数 benchmark 上 prover-friendly variation 不大。 |
| 26–30 | **依赖**：多候选生成、固定 prover；**碰撞**：中；**拒稿理由**：只是 reranking；**killer experiment**：跨两个 prover 与两个 benchmark 稳定有效；**framing**：“Proofability-Aware Autoformalization”。 |

**P05 AdaRetrieve**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** AdaRetrieve；**Pitch**：根据 proof state、compiler error 和检索收益历史，决定检索动作与预算；**RQ**：adaptive retrieval 是否优于 fixed top-k；**Hypothesis**：在相同成功率下显著降成本，或在相同成本下显著提成功；**Gap**：检索重要已被证明，但自适应检索的因果评测薄弱。citeturn8academia0turn26academia0turn31academia3turn26academia3turn22academia1 |
| 6–10 | **最近工作** LeanDojo/ReProver、LeanSearch v2、DRIFT、LeanHammer、TheoremGraph；**差异**：把检索从静态前处理变成 agent action；**为何 Lean**：proof state 和可访问 premises 可观测；**非 Agent baseline**：fixed top-k + one-shot retrieval；**LeanSpec**：非常适合做 policy-side query encoder。 |
| 11–18 | **数据** LeanDojo、VeriSoftBench、Mathlib theorem sets；**方法**：router 决定 no-retrieve / theorem retrieve / premise retrieve / graph-expand / patch retrieve；**obs/action**：obs=goal state,error,retrieval history；act=route + top-k；**metrics**：success, recall@budget, cost, tool calls；**ablation**：oracle/no-retrieve/fixed top-k/adaptive top-k。 |
| 19–25 | **72h smoke**：固定 prover loop，只替换 retrieval policy；**Go**：同成功率 -25% retrieval/compile cost 或同成本 +5pp；**2 周版**：LeanDojo + one repo benchmark；**8–10 周版**：global premise + error-aware routing + memory；**失败模式**：状态信号噪声太大；**负结果价值**：说明 retrieval routing 不是瓶颈。 |
| 26–30 | **依赖**：统一 retrieval API；**碰撞**：中；**拒稿理由**：也许只是更复杂的 heuristic；**killer experiment**：paired fixed-budget evaluation + cross-dataset robustness；**framing**：“Verifier-Aware Adaptive Retrieval for Lean”。 |

**P06 PatchMem**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** PatchMem；**Pitch**：把成功 repair 轨迹存成可 replay 的 verified patches，用于未来错误修复；**RQ**：verified memory 是否比自由文本 memory 更稳定、更可复现；**Hypothesis**：replayable memory 能显著降低 future repair 成本；**Gap**：persistent verifiable memory 明显不足。citeturn30academia0turn30academia1turn24academia2turn23academia1 |
| 6–10 | **最近工作** APRIL、APOLLO、Mechanic、Lean Refactor、SorryDB；**差异**：记忆单位是 patch+precondition+postcondition，而不是摘要文本；**为何 Lean**：patch replay 可机械验证；**非 Agent baseline**：no-memory / free-text scratchpad；**LeanSpec**：可做 patch retrieval。 |
| 11–18 | **数据** APRIL + SorryDB snapshot + MathlibPR edits；**方法**：extract verified patch templates；condition on error/context；replay and validate；**metrics**：reuse rate、delta compile calls、success、memory precision；**ablation**：patch memory vs text memory vs no memory。 |
| 19–25 | **72h smoke**：从 1–2 类错误抽取 patch templates；**Go**：未来 episode 复用率 ≥20%，同成功率 -15% compile/tool cost；**2 周版**：statement/proof repair 双场景；**8–10 周版**：multi-repo + version-aware patch memory；**失败模式**：上下文依赖过强，patch 泛化弱；**负结果价值**：帮助界定“经验记忆”在 Lean 中的有效尺度。 |
| 26–30 | **依赖**：patch store 与 validity checker；**碰撞**：中；**拒稿理由**：memory engineering；**killer experiment**：跨项目、跨版本 replay 仍有效；**framing**：“Replayable Verified Memory for Lean Repair”。 |

**P07 DynAlignBench**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** DynAlignBench；**Pitch**：统一 theorem-level、repo-level、PR-level、time-split、semantic-audit 与 cost logging 的动态 benchmark；**RQ**：当前系统在真实分布下的排序是否改变；**Hypothesis**：加入 time split、repo context 与 semantic audit 后，现有系统排序将显著变化；**Gap**：真实任务与 toy benchmark 差距已被多篇论文证实，但统一评测契约缺位。citeturn23academia3turn23academia2turn32academia1turn31academia2turn31academia1 |
| 6–10 | **最近工作** SorryDB、MathlibPR、VeriSoftBench、Formal Conjectures、Signal-Coverage Matrix；**差异**：强调统一 contract，而非单一 benchmark；**为何 Lean**：可同时测 theorem、repo、PR、kernel-verified trajectories；**非 Agent baseline**：benchmark paper itself；**LeanSpec**：非必要。 |
| 11–18 | **数据** SorryDB snapshot + MathlibPR + ProofNet/Lean-GAP audit subset + VeriSoftBench；**方法**：freeze split before run；log tokens/tool/compile；human semantic audit on sample；**metrics**：success, cost, semantic TS/TO/SO/BF, merge-readiness；**ablation**：with/without repo context；with/without semantic audit。 |
| 19–25 | **72h smoke**：先做 3-way mini benchmark（theorem/repo/PR）和统一 logging schema；**Go**：至少观察到系统排序改变或 compile/semantic 明显分离；**2 周版**：发布 frozen v0.1 + baseline；**8–10 周版**：扩到 dynamic stream 和 time-split；**失败模式**：标注成本过高；**负结果价值**：即使排序不变，也可强力校准社区预期。 |
| 26–30 | **依赖**：数据清洗、审计协议；**碰撞**：低；**拒稿理由**：只是 benchmark；**killer experiment**：证明现有 SOTA 排序在 unified contract 下失真；**framing**：“Evaluation Contract for Lean Agents in the Wild”。 |

**P08 LemmaMiner**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** LemmaMiner；**Pitch**：从 repeated failures 中聚类挖掘 missing lemmas，并验证复用价值；**RQ**：失败轨迹是否包含可重用抽象信号；**Hypothesis**：重复失败状态能导出提高整体 solve rate 的 reusable lemmas；**Gap**：已有 auxiliary lemma 实践，但缺系统学习框架。citeturn29academia2turn23academia0turn23academia3 |
| 6–10 | **最近工作** Beyond the Library、Formal Conjectures、SorryDB、TheoremGraph、LeanSearch v2；**差异**：把失败聚类而不是单次 decomposition 作为 lemma source；**为何 Lean**：引理一旦成立可机械复用；**非 Agent baseline**：no-lemma generation；**LeanSpec**：适合做 clustering。 |
| 11–18 | **数据** SorryDB / Formal Conjectures / selected Mathlib tasks；**方法**：cluster failed states → propose lemma → verify → add to memory/index；**metrics**：lemma acceptance、reuse count、solve-rate delta；**ablation**：cluster-driven vs random proposal。 |
| 19–25 | **72h smoke**：选一个领域、抓重复失败簇；**Go**：得到 ≥5 个被复用≥2次的 lemmas 或 +3pp success；**2 周版**：单领域；**8–10 周版**：跨领域 missing-lemma benchmark；**失败模式**：生成太多近重复/无用 lemma；**负结果价值**：说明失败更多反映 local search 而非 library gap。 |
| 26–30 | **依赖**：failure logging、lemma verifier；**碰撞**：中；**拒稿理由**：构造任务太开放，评价不稳定；**killer experiment**：证明提出的 lemma 对多个题有效；**framing**：“Missing-Lemma Discovery from Repeated Lean Failures”。 |

**P09 RepoCoherence**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** RepoCoherence；**Pitch**：在教材/项目级形式化中维护命名、imports、依赖、refactoring coherence；**RQ**：项目级 coherence 管理能否独立提升成功率与 merge-readiness；**Hypothesis**：coherence-aware planning 对 long-horizon formalization 有增益；**Gap**：工程需求强，但科学切口不够清楚。citeturn24academia1turn30academia3turn23academia1 |
| 6–10 | **最近工作** LeanMarathon、M2F、Lean Refactor、MathlibPR、Beyond the Library；**差异**：聚焦 coherence policy，不做大而全系统；**为何 Lean**：imports/API drift/coherence 可强约束；**非 Agent baseline**：local task solver without global memory；**LeanSpec**：非必须。 |
| 11–18 | **数据** textbook/research repo snapshots；**方法**：project graph + naming/import policy + reviewer agent；**metrics**：build success, regression, duplicate defs, refactor cost, merge readiness。 |
| 19–25 | **72h smoke**：从 1 个小 repo 抽 coherence error taxonomy；**Go**：至少能发现并自动修复一类 project-wide issue；**2 周版**：refactor-only assistant；**8–10 周版**：教材级 agent；**失败模式**：收益主要来自更长上下文，不是 coherence model。 |
| 26–30 | **依赖**：repo analyzer；**碰撞**：高；**拒稿理由**：工程展示大于科学问题；**killer experiment**：在 frozen benchmark 上 isolate coherence factor；**framing**：不建议当前主推。 |

**P10 AgentEvalLean**

| 字段 | 内容 |
|---|---|
| 1–5 | **题目** AgentEvalLean；**Pitch**：在固定基础模型、固定预算下，严格测量不同 agent component 的因果贡献；**RQ**：哪些 agent 组件真的有效；**Hypothesis**：复杂多 Agent 只有部分组件在 Lean 上稳健有效；**Gap**：该 gap 证据最强。citeturn24academia0turn32academia0turn25academia1turn24academia1turn23academia3turn23academia2 |
| 6–10 | **最近工作** A Minimal Agent、OpenProver、Numina-Lean-Agent、LeanMarathon、MathlibPR；**差异**：主张是 causal evaluation，而非新库或新大系统；**为何 Lean**：verifier 提供精确 success signal 和 trajectory logging；**非 Agent baseline**：single-shot + cheap Lean automation；**LeanSpec**：非必须。 |
| 11–18 | **数据** miniF2F/ProofNet/LeanDojo + SorryDB/VeriSoftBench sample；**方法**：same base model + same budgets，对 planning/retrieval/memory/reviewer/parallel 逐个 paired ablation；**metrics**：success, cost, time-to-valid, set overlap, trajectory quality；**ablation**：minimal、+retrieval、+memory、+reviewer、+parallel；**统计**：paired bootstrap / McNemar。 |
| 19–25 | **72h smoke**：搭最小 eval harness，跑 2–3 组件；**Go**：至少一个组件有显著正效应，或明确负结果；**2 周版**：一篇短报告足够；**8–10 周版**：扩到多任务 unified contract；**失败模式**：所有高层组件都无效；**负结果价值**：非常高，本身就是可发表结论。 |
| 26–30 | **依赖**：严格 logging、预算控制；**碰撞**：低；**拒稿理由**：不是“新方法”；**killer experiment**：展示社区常用复杂系统在 fixed budget 下并不优于 minimal agent；**framing**：“Causal Evaluation of Lean Agents Under Fixed Budgets”。 |

### 评分与排序

| Rank | 项目 | 总分 | 主要加分项 | 主要 penalty |
|---|---|---:|---|---|
| 1 | P10 AgentEvalLean | 92 | gap 证据最强；72h 最容易；最能学 Agent science；复现性最好 | “不是新方法” 需要强 framing |
| 2 | P07 DynAlignBench | 90 | benchmark/data readiness 高；time-split + semantics + cost 价值大 | 审计成本；需防止只成 benchmark paper |
| 3 | P05 AdaRetrieve | 85 | API-first；LeanSpec 可用；科学问题清楚；跨 benchmark 可测 | 需要非常严格 fixed-budget 对照 |
| 4 | P01 BoundaryPatch | 82 | 直击 compile boundary；72h 可做；与课程最贴 | 与 repair literature 相邻，需强调 local typed edit |
| 5 | P06 PatchMem | 82 | 新颖性与 Agent value 高；可复用 LeanSpec | memory 泛化风险 |
| 6 | P04 ProvableForm | 76 | 科学问题清楚；可与 LeanSpec 自然衔接 | 候选生成与信号构造难 |
| 7 | P08 LemmaMiner | 76 | 上限高；有 library-growth 价值 | 工程与评测难度高 |
| 8 | P02 Sketch2Lean-IR | 74 | 贴近暑校技术原语；表示层新问题强 | representation story 容易被认为技巧性 |
| 9 | P09 RepoCoherence | 69 | 有真实项目价值 | concurrent work 高；工程色彩浓 |
| 10 | P03 LeanSpec-Critic | 68 | 与现有资产衔接最好 | faithfulness 赛道过于拥挤 |

**最安全的 Top-3**：P10、P07、P05。  
**上限最高的 Top-3**：P08、P06、P02。  
**最适合暑校汇报的 Top-3**：P10、P07、P01。  
**最适合学习 Agent 研究的 Top-3**：P10、P05、P06。  
**最能延续 LeanSpec 的 Top-3**：P05、P04、P06。  
**最适合 API-first 实验的 Top-3**：P10、P05、P01。  
**最可能遭遇 concurrent work 的 Top-3**：P03、P09、P01。  
**明确不建议当前重仓**：P03、P09。理由分别是 faithfulness critic 赛道高度拥挤，以及 project-coherence 更像“大系统工程问题”而非短期内可证伪的科学问题。citeturn31academia1turn31academia2turn24academia1turn30academia3turn23academia1

## 2026-07-16 审计后决策

以上是 Deep Research 的原始候选卡和先验排序，保留以便追溯，不视为最终结论。完整复核见 [`project_scores.csv`](project_scores.csv) 和 [`novelty_collision.md`](novelty_collision.md)。复核后的主排序为：P10（固定预算因果评测）、P05（verifier-aware adaptive retrieval）、P07（严格重定义的统一 benchmark）、P02（typed sketch/IR 表示）、P04（faithfulness gate 后的 proofability selection）。

P03 已停止为独立项目；P09 已停止宽泛的 repository-coherence framing；P01 只保留为 P02/P10 的 edit-representation 对照；P06 只保留为 verified-memory 因子；P08 暂列 reserve。原始分数没有被覆盖，新的分数、证据编号、10 项核验字段和 go/no-go 决定以 CSV 为准。
