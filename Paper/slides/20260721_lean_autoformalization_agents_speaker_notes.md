# 讲稿：探索 Lean 上的 Autoformalization Agent

总时长 20 分钟。主讲负责 slides 1–8、11–17；合作同学负责 slides 9–10 的 M2F 单例轨迹。

## Slide 1–2（1.5 分钟）

开场先把问题从“模型会不会输出 Lean”提升到“能否有证据地完成一个形式化闭环”。本报告不是宣称某个系统已经可靠理解数学，而是把 Lean 可观察的信号和不被它覆盖的语义风险分开。

## Slide 3–5（3.5 分钟）

用 pipeline 解释 Lean：parser、elaborator、typechecker、kernel 逐层缩小错误空间。强调 kernel accepted 的意义很强，但只能证明当前形式项在当前环境有效；自然语言到 formal target 的对应关系仍需额外验证。

## Slide 6–8（3 分钟）

研究脉络按机制而不是 headline 分数讲。PDA 的贡献是过程信号；Numina 说明通用 coding agent 可通过 MCP 与 Lean 互动；M2F 关键在 verifier-guided accept/revert；LeanMarathon 处理长程共享状态。不要把论文之间异构模型、预算和数据的数字直接排序。

## Slide 9–10（4 分钟，合作同学）

交接时说明演示展示的是 M2F 风格流程。演示必须显示：输入来源、当前候选、Lean observation、patch、accept/revert。若是本地 adapter 或外部结果，直接标明，不能称为原论文可复现 runtime。

## Slide 11–14（4 分钟）

解释 Provisional-36 的由来与边界。重点说 14 条迁移失败不是模型失败。再解释 C0/C1/C2 的工具政策：C1 与 C2 都会利用 Lean；C1 读 raw stderr，C2 只允许远程 `lean_run_code` 独立片段。跨机时 file-path LSP 工具不能审计本地工作区。结果页只读 `summary.json`，未运行的条件保留 NOT_RUN。

## Slide 15–17（3.5 分钟）

读结果不能超出合同：C0→C1 是系统包变化；C1→C2 才接近 MCP 增量。展示 2–3 条 raw trajectory 的错误分类，而不是只报总分。结尾回到语义审计、冻结 benchmark、matched-budget ablation 三件下一步。

## Appendix

有人问“为何不用 full NLLEAN50”：当前 reference normalization 仍是 36/50，因此 full score 会把环境迁移失败混进模型失败。有人问“为何不把 proof track 当 proof 成功”：当前 proof 文本与 statement fallback 重复，reference 是 declaration wrapper，不是可对照 proof body。
