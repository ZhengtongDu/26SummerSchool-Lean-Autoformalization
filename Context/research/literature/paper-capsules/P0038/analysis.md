# P0038 精读：OpenProver

## 个人评价

- **创新性：** OpenProver 不是新的 Lean tactic algorithm，而是一个很干净的 Planner-Worker-Verifier system surface：Whiteboard 管短期 plan，Repository 管长文本/verified snippets，Workers 独立探索，Verifiers blind-check，用户可实时介入。
- **技术亮点：** run state 全落盘可恢复；Lean items 写入 Repository 前自动验证；Workers 可 `lean_verify/lean_search/lean_store`；linear-rollout baseline 与 OpenProver 在相同 100k-token budget 下比较。
- **核心警告：** 论文只有 185 个 ProofNet theorems、两个模型和一张结果表，没有 component ablation、seeds、hardware、cost/compile-call accounting。57.3% 不能告诉我们 gain 来自 planner、parallelism、verifier、memory、retrieval 还是更多有效 context management。

## 1. Citation and version

Matěj Kripner and Milan Straka. *OpenProver: Agentic and Interactive Theorem Proving with Lean 4*. arXiv:2607.09217v1 [cs.AI], 10 July 2026. 本次读取 v1 PDF，SHA-256 `04d04178d9a15f3e21d50e38d7fff641317eab04b51fb3cd39675cf5b1faedc1`，7 页。

## 2. Publication status

PDF 是 conference system-paper 版式；官方仓库 citation 写 19th Conference on Intelligent Computer Mathematics（CICM 2026）。论文首页本身未在可见文本中写 venue，因此 metadata 保留“CICM 2026，repository evidence”边界。

## 3. Problem definition

给定 `theorem.md` 和可选含 `sorry` 的 `theorem.lean`，Planner 在 token budget 内维护全局 plan/state，派发并行 Workers 探索证明、lemma、counterexample 或 formalization；每个 Worker 输出由独立 Verifier 批评；找到 proof 后可继续 formalize/repair，最终输出 `proof.md`、`discussion.md` 和可选 `proof.lean`。来源：Abstract；Figure 1；Algorithms 1-2。

## 4. Why the problem matters

作者希望连接两类需求：自动系统需要可重复、可量化评测，frontier mathematics 又需要人类监控与方向修正。Lean 提供 hard verification，TUI 提供人工 steering。来源：Introduction；Section 3。

## 5. Inputs and outputs

- **输入：** NL theorem、optional Lean theorem、budget、optional human feedback。
- **中间状态：** Whiteboard、Repository items、Planner/Worker histories、verified Lean snippets。
- **输出：** informal proof、discussion trace、optional verified Lean proof；失败时保存完整 run state。

来源：Algorithms 1-2；repository output layout。

## 6. Formalization granularity

主粒度是 theorem-level long-horizon search；Repository item 可以是 NL lemma、observation、literature note 或 Lean sublemma。不是 tactic-level policy，也不是 project/repository maintenance benchmark。

## 7. Lean/Mathlib version

论文只说集成 Lean 4，没有在 PDF 中给 toolchain/Mathlib commit。审计当前 ProofNet port `Kripner/ProofNet@5da820b...` 固定 Lean 4.27.0 与 mathlib `a3a10db0...`，但这只能描述当前 release，不能无条件当作 paper run environment。来源：Section 2.4；repo manifest。

## 8. Dataset construction

论文使用 ProofNet 的 Lean 4 port，评测 185 formal theorems。当前代码把 ProofNet JSONL 的 header/formal statement 包装成含 `sorry` 的 standalone file；若 header 缺 `import Mathlib` 则补上。论文没有给从原 ProofNet 到 185 题的筛选、失败构建或 exclusion manifest。

## 9. Train/dev/test split

论文只写 185 ProofNet formal theorems，没有说明来自 valid、test 或合并 split，也没有 development set 用于调 prompts/architecture。当前 repository runner 支持 `valid`/`test`，但不能反推 paper table 的 exact item list。来源：Section 4；current `run_proofnet.py` audit。

## 10. Contamination controls

没有模型 pretraining overlap、prompt development leakage、duplicate theorem 或 ProofNet port drift audit。Kimi K2.5/Leanstral 可能见过公开 ProofNet；formal verification防止错误 proof，却不防记忆 benchmark statement/proof。来源：Section 4（未报告）。

## 11. Method

每个 Planner step 输入 Whiteboard、Repository summaries、recent history 与 theorem，生成 CoT、free-form output 和 action list；actions 并行执行，结果追加 history。`spawn` 启动彼此隔离的 Workers；每个 finished Worker 启动不看其 CoT 的 Verifier。Planner 可更新 Whiteboard、读写 Repository、search literature、提交 informal/formal proof。来源：Section 2.1；Table 1；Algorithms 1-2。

## 12. Agent state, actions, observations and tools

- **state：** Whiteboard $W$、Repository $R$、history $H$、theorem $T$、remaining budget。
- **actions：** `spawn/read_items/write_items/read_theorem/write_whiteboard/literature_search/submit_*`。
- **observations：** Worker result、Verifier critique、Lean errors/warnings、Repository summary、user feedback。
- **tools：** `lean_verify`、`lean_search`、`lean_store`，以及 non-isolation 下 web literature search。

来源：Figure 1；Table 1；Sections 2.1-2.4。

## 13. Retrieval component

`lean_search` 用 LeanExplore 做 Mathlib semantic search，返回 top-$k$ definitions；Repository items 由 slug/summary 做 agent-managed retrieval；non-isolation 还可 literature search。论文未报告 $k$、query policy、frequency、hit rate 或 retrieval ablation。来源：Section 2.4。

## 14. Verifier/compiler feedback

每个 Worker 有独立 NL Verifier，且 Verifier 不看 Worker reasoning trace以降低同路径偏差。Lean verifier 用于 final proof、intermediate Lean Repository item 和 Worker tool calls；invalid Lean items 不入库，errors/warnings 反馈 Planner。来源：Sections 2.1, 2.2, 2.4。

## 15. Memory

Whiteboard 是每步输入的 compact scratchpad，建议记录当前 plan、failed attempts 与待回访 ideas；Repository 存详细失败证明、verified lemmas 和 literature summaries；Planner 每步看到所有 item slugs/summaries。run state 全落盘、可 resume。这是 P10/P06 值得审计的显式 memory design。来源：Section 2.2；repository README。

## 16. Search/planning

主循环是 linear Planner steps，step 内 parallel Workers；没有显式 tree value/search frontier。停止条件是 proof found 或 budget exhausted；formal proof 可以在 informal proof 后继续迭代。来源：Sections 2.3-2.4；Algorithms 1-2。

## 17. Reward or selection signal

没有训练 reward。Planner 依据 prompts、Worker/Verifier text 与 Lean hard feedback选择下一步；最终 success 是 verified proof。人工模式还可以 accept/reject action batch并提供 feedback。来源：Sections 2.1, 3。

## 18. Baselines

唯一 controlled baseline 是同一 underlying model 的 linear conversation rollout，在相同 100k tokens 下可 unlimited Lean verifications。模型为 Kimi K2.5 和 Leanstral。没有 no-verifier、no-memory、single-worker、no-retrieval、no-whiteboard、same-parallelism 或 minimal-agent baseline。来源：Section 4。

## 19. Metrics

185 theorem 上的 verified success percentage under 100k tokens/problem。没有 pass@$k$、mean/median tokens-to-proof、wall time、dollar cost、number of LLM calls、Lean calls、worker utilization、resume rate、variance 或 interactive human-time metric。

## 20. Main quantitative results

Kimi K2.5：Linear Rollout 36.8%，OpenProver 57.3%，绝对 +20.5 points。Leanstral：21.1% -> 28.1%，绝对 +7.0 points。来源：Table 2, PDF p.5。

## 21. Ablations

没有。论文称 Table 2 展示 automatic verification enabled quantitative ablation 的潜力，但实际上只比较 full OpenProver 与 linear rollout。无法判断 planner、parallel workers、blind verifier、Whiteboard、Repository、Lean tools 或 retrieval 的边际贡献。

## 22. Cost and compute

预算是 100k tokens/problem；linear baseline 允许 unlimited Lean verifications。hardware、parallel worker count、planner/worker token allocation、prompt cache、token定义、wall time、API price、retry/rate-limit、temperature 和 seeds均未报告。fixed-token 不等于 fixed latency/compute，尤其 OpenProver 可并行 Worker。来源：Section 4。

## 23. Failure taxonomy

论文未提供 quantitative taxonomy。架构层面可见 failure 包括 wrong proof direction、counterexample ignored、invalid Lean item、formalization比 informal proof 更难、context overflow、budget exhausted、unproductive Worker 和 planner action misselection。TUI 允许用户中断 unpromising Worker，但 autonomous experiment没有记录这些类别。

## 24. Semantic-faithfulness evaluation

formal statement 固定，final Lean proof由 verifier检查；NL proof/Repository observations 的正确性由 LLM Verifier文本批评，没有人工 correctness audit。interactive steering 的益处也未做人类研究。Formal verification保证 theorem inhabitation，不保证 intermediate NL explanations faithful。

## 25. Code/data availability

MIT 仓库 `Kripner/openprover` 可安装，审计 commit `e200251b34349ab6c34548d30319abde86cb6bc6`；包含 provider adapters、TUI、planner/worker loop、Lean tools、benchmark runners和 on-disk traces。ProofNet port commit `5da820b...`。但 current repo 在 paper submission 后仍修 benchmark/build/runner，paper Table 2 没有冻结 commit/run archive。

## 26. Reproduction difficulty

**中高。** code 与 benchmark port 公开，基本系统可运行；exact Table 2 受 model endpoint/version、prompt/code drift、missing item manifest、hardware/parallelism 和 seeds 阻碍。Leanstral run最有希望重现，Kimi endpoint更易漂移。

## 27. Strongest contribution

把 Planner memory、independent Workers/Verifiers、Lean verified Repository 和 interactive TUI 整合成一个公开且可恢复的系统，而不是只给论文 pseudocode。

## 28. Strongest limitation

实验无法做 component attribution；两个模型、一项 benchmark、一种 token budget不足以支持“哪个 agent feature必要”的结论。

## 29. Claims not supported by experiments

- “reproducible evaluation”受未冻结 commit、model endpoint、item list 和 seeds限制。
- interactive human-AI synergy没有 user study。
- blind Verifier 减少 bias 是设计假设，无对照。
- Whiteboard/Repository 扩展 effective context 无 memory ablation。
- model-agnostic generality只由两个模型支撑。

## 30. Direct implication for my project

P10 必须直接对照 OpenProver，并以它的 visible state/action/tool schema 设计 logging；novelty 应来自 fixed-budget component causal science，而非再搭一个 planner-worker agent。P06 可借鉴 verified repository item，但需加入 replay/evaluation，而不是仅保存 notes。

## 31. Possible reusable implementation

- compact Whiteboard + summarized unbounded Repository；
- invalid Lean item cannot enter memory 的 hard gate；
- Worker/Verifier trace isolation；
- on-disk resumable run schema；
- linear-rollout same-token baseline；
- TUI action approval/interruption controls。

## 32. Novelty threat to each candidate project

| Project | Threat | Evidence and boundary |
|---|---:|---|
| P01 BoundaryPatch | 中 | 有 iterative Lean repair，但无 typed local edit study。 |
| P02 Sketch2Lean-IR | 低-中 | formalizes NL proof，无显式 IR。 |
| P03 LeanSpec-Critic | 低 | statement固定，Verifier评Worker proof而非 NL/Lean alignment。 |
| P04 ProvableForm | 低 | 不选 statement candidates。 |
| P05 AdaRetrieve | 中 | 有 LeanExplore/web/repo retrieval，无 adaptive routing evaluation。 |
| P06 PatchMem | **高** | verified Repository + Whiteboard 是显式 memory foil；无跨题 patch replay。 |
| P07 DynAlignBench | 中 | 自动 trace/verification适合 benchmark，但只报 aggregate solve rate。 |
| P08 LemmaMiner | 中 | Workers可产/存 lemmas，没有跨题 mining。 |
| P09 RepoCoherence | 中 | on-disk repository但非 evolving Lean codebase。 |
| P10 AgentEvalLean | **关键** | 直接占据 Planner-Worker-Verifier + fixed-token baseline；剩余 novelty是严格 causal protocol。 |

## 33. One experiment this paper makes necessary

冻结同一 code/model/ProofNet item list，在 25k/50k/100k budgets 下全因子比较 linear、planner only、+parallel workers、+blind verifier、+Whiteboard、+Repository、+Lean search；固定总 generated tokens、max parallelism 和 Lean calls，报告 paired solves、tokens-to-solve、wall time、cost、tool calls、memory reads/writes 与 failure types。

## 34. Questions or contradictions requiring cross-paper checking

1. Table 2 的 185 题具体来自 ProofNet 哪个 split/commit？
2. Kimi/Leanstral 的 planner、worker、verifier是否同一模型和同一 reasoning effort？
3. parallel Workers 相比 linear rollout 是否获得额外 wall-clock/compute advantage？
4. Whiteboard、Repository 与 recent history 各自贡献多少？
5. `lean_search` 与 `lean_store` 在成功题中的实际调用率/边际收益是多少？
6. 与 P0017 Minimal Agent 在相同 budget/toolset 下，额外 scaffolding 是否仍有收益？
