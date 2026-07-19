# 决策日志

## 2026-07-16

### D001：使用项目内的 read-paper workspace

父级 `ReadPaper` 目录为只读，因此在 `research/readpaper_skill` 创建项目内 workspace，并遵循已安装 skill 的准备、PDF 文本提取、资产提取和视觉核验流程。这样既保留实际阅读证据，也不改动原有 vault。

### D002：将 Deep Research 包视为 starter pack

handoff 实际包含 40 篇论文条目，而非已经完成的 120-160 篇文献库。六个月 concurrent-work discovery 已完成后暂停广泛搜索；仅允许会改变 novelty、baseline、benchmark 或矛盾结论的论文升级。

### D003：将 FormalRx 加入为 P0041

FormalRx（arXiv:2607.04655v1，2026-07-06）完成了全文精读，并分别检查了其 HF dataset/model revision。它关闭了独立 P03 的空间，并提高了 P07/P10 对 semantic feedback 的基线要求。

### D004：重构 P10

P10 现在是因果评测项目。LeanMarathon、OpenProver、Numina、A Minimal Agent、APOLLO 和 M2F 表明，新 multi-agent topology 本身不足以构成贡献。必须使用同一模型与 matched-budget ablation。

### D005：停止 P03 和宽泛的 P09

停止 P03，是因为 FormalAlign、BPF、Signal-Coverage 和 FormalRx 已覆盖 critic/faithfulness 的主要空间。停止宽泛 P09，是因为 M2F、LeanMarathon、MathlibPR 和 VeriSoftBench 已覆盖 repository coherence 的主要能力表述。

### D006：收窄 P01/P06

P01 仅作为 typed/local edit representation 因子保留。P06 仅作为 P10/P05 内的 verified、version-aware patch replay 保留；generic repair memory 不是主项目。

### D007：升级 retrieval baseline

P0026 LeanHammer、P0027 图/文本 premise selection 和 P0014 Lean Refactor 均已全文精读，因为它们改变 P05/P06 的最强 baseline 集。P0014 承诺的 strategy-bank/checkpoint 尚不可独立获取，因此仅使用带来源位置的论文方法事实。

### D008：冻结三个互补 pilot

P01 测量表示，P02 测量 verifier-aware retrieval/repair，P03 测量 semantic benchmark 有效性。合同完整且标记为 `frozen_not_started`；尚未运行大规模实验。

### D009：保持 AAAI 工作边界

LeanSpec-MVCL-Retrieval 始终是两阶段、多视图 retrieval encoder。它的指标与资产可作为 query/reranking baseline，不能被解释为 theorem equivalence、semantic certification 或 Agent causality 的证据。

### D010：停止扩张并转向 preflight

下一步是 checksum、环境与专家协议的 preflight。除非新论文会改变评分、碰撞、benchmark contract、baseline 集或矛盾结论，否则不再扩展 related work。
