# Lean Autoformalization Exploration

这是 Lean statement/proof autoformalization 的研究与工程工作区。当前目标是把自然语言数学文本转换为 Lean，并将 `validity`、`faithfulness`、`proofability` 与 `repository correctness` 分开记录。

主线是 `NLLEAN50-v1`：20 条 theorem statement、5 条 definition、25 条 NL-proof-to-Lean-proof。候选文本在 `Experiment/benchmarks/NLLEAN50/selection/nl_text_candidates.jsonl`；本地静态目录在 `Experiment/benchmarks/NLLEAN50/site/index.html`。这两者均为内部候选数据面，不是公开 release。

NLLEAN50 的唯一正确性门禁是：50 条 reference 全部在服务器 Lean `v4.32.0` / Mathlib `81a5d257c8e410db227a6665ed08f64fea08e997` 中正常编译，且无 `sorry`、`admit`、`axiom`、`unsafe`。人工审批、blind review 与 license verdict 不再阻塞内部评测，但没有独立语义协议时，不能把 compile pass 表述为 faithfulness。

完成编译门禁后，主实验只比较四个条件：`bare_llm`、`codex_5_6_without_lean_mcp`、`codex_5_6_with_lean_mcp`、`m2f_adapter`。所有结果按 theorem/definition/proof track 分开报告 validity、calls、tokens、cost、wall time 和逐题 trajectory。

## Repository map

- `Context/`：当前研究理解与文献事实。
- `Experiment/`：代码、数据合同、输入、轨迹、原始结果与验证工具。
- `Paper/`：综述、图表和汇报材料。
- `Task/`：当前目标、批准计划与执行协议。
- `Inbox/`：当前进度与待审阅草案。
- `Env/`：Lean、Python 和模型调用环境边界（不保存 secret）。
- `tutorial-site/`：与研究材料物理隔离的 Lean 教程源码。
- `Archive/`：历史方案与迁移证据。

## Quick checks

```bash
conda run -n dzt python3 Experiment/benchmarks/NLLEAN50/tools/validate_benchmark.py
conda run -n dzt python3 Experiment/benchmarks/NLLEAN50/tools/materialize_candidate_texts.py \
  --cache-dir /path/to/pinned-source-cache
conda run -n dzt python3 -m unittest discover -s Experiment/benchmarks/NLLEAN50/tests
```

`--require-frozen` 仅在 public/gold 均已生成且 50 个 normalized references 均通过服务器 Lean `v4.32.0` 编译后应成功。真实模型运行前仍须按 `Task/APPROVED_PLAN.md` 创建 goal，并冻结模型、MCP manifest、预算、输入/环境 checksum、trajectory 与 API ledger。
