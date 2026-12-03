# Current Objective

- **状态：** `nllean50_compile_gate_then_m2f_comparison`
- **主线：** 先完成 `NLLEAN50-v1` 的 50 条文本物化与服务器 Lean `v4.32.0` reference compilation；随后只围绕 M2F 做四方案比较。
- **数据门禁：** 不要求人工审批、双人 blind review 或 license verdict。每条 reference 必须在固定 Lean `v4.32.0` / Mathlib `81a5d257c8e410db227a6665ed08f64fea08e997` 中 `kernel_accepted`，并且无 `sorry`、`admit`、`axiom`、`unsafe`。
- **文本位置：** `Experiment/benchmarks/NLLEAN50/selection/nl_text_candidates.jsonl`；它是内部候选文本目录，不是 `public/` 或公开 release。
- **本地站点：** `Experiment/benchmarks/NLLEAN50/site/index.html`，仅本地静态审阅使用。
- **服务器环境：** `10.130.136.14` 的官方验收环境是 Lean `v4.32.0` / Mathlib `81a5d257...`；reference compilation 只在独立 `/root/nllean50-v432` workspace 中进行。`/root/guangxuan`/`m2f_agent` 没有可解析 git commit，不能作为 M2F 复现来源 claim。

## 评测条件

| ID | 条件 | 工具边界 | 目的 |
| --- | --- | --- | --- |
| C0 | `bare_llm` | 单次生成；无 Lean/tool call | 无工具 LLM 基线；运行前固定具体 model ID |
| C1 | `codex_5_6_without_lean_mcp` | Codex 5.6；Lean MCP 关闭；无 compiler feedback | 非形式化专用通用商业模型的无工具条件 |
| C2 | `codex_5_6_with_lean_mcp` | 同一 Codex 5.6、同一 prompt/budget；仅开放固定 Lean MCP | 隔离 Lean 工具观测与调用的增益 |
| C3 | `m2f_adapter` | NL 初始化 -> M2F planner/executor/Lean verify/repair | 定制 Agent 管线；复现 M2F 的 verifier-guided repair 机制 |

C1/C2 必须使用同一 model snapshot、初始 prompt、输入 checksum 和 generation/Lean-call 上限。C3 使用相同的 initial-model contract；由于现有 M2F 是 Stage-2 repair，NL-to-Lean adapter 必须明确记录，不能表述为原论文端到端的无改动复现。

## 可报告指标

分别在 theorem / definition / proof 三个 track 报告 `first_pass_validity`、`final_validity`、model/Lean/MCP calls、tokens、cost、wall time、rounds 与逐题 trajectory。当前不使用人工语义标签，因此结论限于 Lean validity、成本与工具效应；`natural_language_faithfulness` 显式标记为未测量。

## 执行边界

本文件只批准数据准备和评测设计。真实调用前仍须建立 goal，并冻结具体 `bare_llm` model ID、Codex 5.6 access path、MCP tool manifest、M2F source hash、预算、输入/环境 checksum 与 trajectory/API ledger；这不是人工审批门禁，而是可复现运行合同。
