# Deep Research 报告核验

审计日期：2026-07-16。输入为 `/private/tmp/deep-research-report.md` 及其提取到 `Experiment/artifact-index/` 的 handoff 文件。该报告被视为 hypothesis/triage 文档，而不是证据本身。只有能映射到完整 `read-paper` 分析，或映射到独立审计的 repository/dataset 的论文事实，才被采纳。

## 已核验内容

- handoff 包含 40 条论文记录、21 条 `must_read` 和 6 条 `second_tier`。报告提出的 120-160 篇规模是目标，而不是实际交付 starter pack 的大小。
- 每篇 must-read 都已有从 PDF 导出的 `analysis.md`，包含 34 个必需字段，以及 `metadata.json`、`reproduction.md`、`assets.md` 和对应的 `Experiment/literature-audit/readpaper-workspace/*_skill_read.md`。每篇 PDF 均按已安装 skill 完成准备、文本提取、资产提取和视觉核验；具体证据边界写在各自分析中。
- P0041 FormalRx 作为 concurrent-work upgrade 加入并完成审计；公开的 HF test revision 与 model card 也与论文内容分开核验。
- P0014、P0026、P0027 因会改变 P05/P06 的 novelty 或 baseline 判断而升级精读，现均已完成。P0014 的论文级 strategy-bank/checkpoint release 仍不可获得，因此可作为方法 baseline，但不能直接复现。
- Lean-GAP version 7、Lean `v4.29.1`、Mathlib `5e932f9`、MathlibPR HF revision、SorryDB/VeriSoftBench repository revision，以及 FormalRx-Test HF revision 均作为独立 artifact 事实记录。

## 对报告层面主张的修正

| 原报告主张或隐含结论 | 审计结果 | 修正后的使用方式 |
|---|---|---|
| 泛化的 compile success 是 semantic alignment 信号 | 否决 | P0011/P0036/P0018 显示 compile/type/proof/faithfulness 是不同 cell |
| FormalAlign 代码已可用 | 部分支持或不支持 | 发现数据/扰动工具；核心训练与评测实现未验证 |
| DRIFTBench 已发布且可直接使用 | 不支持 | 项目页未暴露可用 code/data 下载；Table 1 prose 与行计数冲突 |
| P03 独立 critic 是 top candidate | 否决 | FormalAlign、BPF、Signal-Coverage 和 FormalRx 使其不适合作为主项目 |
| P01 泛化 local repair 有 novelty | 否决 | M2F VeriRefine、APOLLO、Mechanic、APRIL 和 Compile-to-Compress 已覆盖宽泛主张 |
| P07 的 collision risk 很低 | 已过时 | Lean-GAP、BPF/DRIFTBench、FormalRx、Signal-Coverage、MathlibPR、SorryDB 和 VeriSoftBench 显著提高门槛 |
| P10 可以设计一个新的 multi-agent architecture | 否决 | LeanMarathon、OpenProver、Numina 和 A Minimal Agent 要求改为 causal evaluation framing |
| 零 `sorry`/CI 通过能证明 source faithfulness | 否决 | LeanMarathon 的 unit-distance failure 是直接反例 |

## 本仓库采用的证据层级

1. 从视觉核验 PDF 获得的论文事实，并标注 section/table/figure/equation/appendix 位置。
2. 来自固定 revision 的 repository/dataset/supplement 事实，单独存于 `reproduction.md` 或 `metadata.json`。
3. 带 confidence 和 contradicting papers 的跨论文推断，记录在 `evidence_registry.jsonl`。
4. 项目 hypothesis 或 pilot threshold，绝不写成论文结论。

机器可读 registry 位于 [`evidence_registry.jsonl`](../../artifact-index/evidence_registry.jsonl)，源路径映射位于 [`claim_source_map.csv`](../../artifact-index/claim_source_map.csv)。proposal 必须引用 registry ID，而不能引用无法追溯的报告原文。

## 停止状态

最近六个月的 concurrent-work 搜索已在 discovery/triage 层面完成；top-5 的 closest-work 计数也已记录。广泛文献扩展已暂停，资源转向实验 preflight。严格的“连续十篇新增论文均不改变 taxonomy、novelty 或实验设计”条件尚未被证明，且 BPF/DRIFTBench release 与 P0014 artifact 仍是外部风险。完整状态见 [`STOP_CONDITION_AUDIT.md`](../../../Context/research/project-selection/STOP_CONDITION_AUDIT.md)。三个 pilot contract 已冻结，但没有运行任何大规模实验。
