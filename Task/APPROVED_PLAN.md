# Approved Plan: NLLEAN50 Compile Gate and M2F Four-Condition Evaluation

批准日期：2026-07-20。本计划取代此前以人工 blind review 为冻结条件的路径；P00 保留为离线工程基线，但不作为比较条件。

## A. 数据准备与唯一门禁

1. 将 50 条内部候选文本写入 `selection/nl_text_candidates.jsonl`，保持 `sample_id`、track、locator、source hash 与 extraction status。
2. 将 50 条 reference 移植到服务器固定 Lean `v4.32.0` / Mathlib `81a5d257c8e410db227a6665ed08f64fea08e997`，每条生成 `gold/normalized/NL50-*.lean`。
3. 对每条 artifact 执行 Lean 编译；仅接受 `kernel_accepted` 且无 `sorry`、`admit`、`axiom`、`unsafe`。`50/50` 成功后，生成对应 `public/tasks.jsonl`、`gold/tasks.jsonl` 和 checksum。
4. human review、blind review 与 license verdict 不再是运行门禁；它们若存在仅保留为来源 metadata。没有语义标签时不得把 compile pass 说成 faithfulness。

## B. 四个评测条件

| 条件 | 固定设置 | 允许的可变因素 |
| --- | --- | --- |
| C0 `bare_llm` | 50 个 `PromptTask`、单次输出、无工具、无 Lean feedback | 运行前写明 bare model ID 与 token cap |
| C1 `codex_5_6_without_lean_mcp` | Codex 5.6、与 C2 相同 prompts、temperature、token cap、初始输出数 | Lean MCP/tool policy 为 off |
| C2 `codex_5_6_with_lean_mcp` | 与 C1 同一 Codex 5.6 与预算 | 固定 Lean MCP manifest：compile、diagnostic、goal/context lookup；所有 call 落 trajectory |
| C3 `m2f_adapter` | 与 C1/C2 相同 initial-model contract；M2F source hash 固定 | planner/executor/repair、bounded local patch、Lean verify；statement 变更必须落 diff |

C1 vs C2 是 Lean MCP 的直接 paired comparison；C3 与其余条件是系统级比较，必须同时报告额外调用和成本，不能把差异完全归因于单个 M2F 模块。

## C. 运行顺序

1. **Preflight：** 在服务器独立 `/root/nllean50-v432` workspace 锁定 Lean `v4.32.0` + Mathlib `81a5d257...`；不得将 legacy v4.29 `.olean` 混入 reference 环境。`/root/guangxuan` 可只作为同锁 Mathlib 的只读来源，`m2f_agent` 仍须另行冻结 source hash。随后固定 Codex 5.6 access path、MCP tool manifest；对每个 track 抽 2 条做非计分 smoke。
2. **Freeze run contract：** 创建 goal；写入模型 ID、prompt hash、环境 checksum、input checksum、network policy、每条件 token/model/Lean/MCP call 上限、stop rule 和 API ledger 路径。
3. **Full run：** 四条件均覆盖全部 50 条；C1/C2 的题目顺序和随机性一致，跨 sample memory 关闭。
4. **Evaluation：** 分 track 输出 first/final compile validity、成功集合 overlap、per-item transition、calls/tokens/cost/time 和失败诊断。报告配对差异及区间；不报告人工 faithfulness 结论。
5. **Conclusion：** 若 C2 在 C1 同预算下提高 final validity 且成本增幅可接受，可归因于固定 Lean MCP；若 C3 更高，只能称为“在该系统预算下的 end-to-end 优势”。

## D. 非目标

- 不比较跨论文 headline score，不宣称 M2F 原论文端到端复现已经完成。
- 不在未完成 Lean `50/50` compilation 时启动计分模型运行。
- 不把编译通过替代自然语言忠实性。
