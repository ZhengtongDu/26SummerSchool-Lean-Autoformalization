#!/usr/bin/env python3
"""Render the Marp source and a separate 20-minute speaker script from run facts."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def result_table(run: Path) -> str:
    path = run / "marp_results.md"
    return path.read_text(encoding="utf-8").strip() if path.is_file() else "| 条件 | 完成条数 | Lean validity | 语义对齐 |\n|---|---:|---:|---|\n| C0/C1/C2 | NOT_RUN | NOT_RUN | UNKNOWN |"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "20260721_lean_autoformalization_agents.md")
    parser.add_argument("--notes", type=Path, default=ROOT / "20260721_lean_autoformalization_agents_speaker_notes.md")
    args = parser.parse_args()
    summary = json.loads((args.run / "summary.json").read_text(encoding="utf-8")) if (args.run / "summary.json").is_file() else {}
    external = summary.get("m2f_external", "PENDING_EXTERNAL")
    external_status = external.get("status", "PENDING_EXTERNAL") if isinstance(external, dict) else external
    table = result_table(args.run)

    deck = f'''---
marp: true
theme: default
paginate: true
size: 16:9
style: |
  section {{ font-family: "Aptos, PingFang SC, Microsoft YaHei, sans-serif"; color: #182230; padding: 48px 68px; }}
  h1 {{ color: #0B3B73; font-size: 46px; }}
  h2 {{ color: #0B3B73; font-size: 34px; }}
  h3 {{ color: #136F63; }}
  strong {{ color: #9F3A2A; }}
  code {{ font-family: "SFMono-Regular, Menlo, monospace"; font-size: 0.85em; }}
  table {{ font-size: 0.67em; }}
  blockquote {{ border-left: 6px solid #20A4F3; color: #334155; }}
---

<!-- _class: lead -->

# 探索 Lean 上的 Autoformalization Agent

## 从自然语言翻译到可验证、可修复的形式化闭环

AI4Math 夏校 · 20 分钟技术汇报 · 2026-07-21

---

# 要回答的不是“模型会不会写 Lean”

> **Autoformalization Agent** 的目标是：在固定 Lean 环境中，持续把自然语言数学转化为可检查 artifact，并保留为何接受、为何回退的证据。

- 输入：自然语言命题/证明、受限环境与预算
- 输出：Lean artifact、编译诊断、工具轨迹、停止原因
- 核心张力：**Lean 证明形式正确，不自动证明自然语言没有被改义**

---

# Lean 把“是否有效”拆成四个可观察层

```text
Lean source
  → parser              语法是否成形？
  → elaborator          名称、隐式参数、typeclass 能否补全？
  → type checker        项的类型是否匹配目标？
  → kernel              证明项是否由可信核心接受？
```

`kernel accepted` 是强 validity 信号；**faithfulness** 仍需要 reference 对齐或人工语义审查。

---

# Agent = 状态、动作、观察和预算组成的闭环

```text
state: NL + candidate + Lean context + diagnostics + budget
  ↓ plan / generate / inspect / retrieve / repair
candidate → Lean verifier → observation
  ↑ accept / revert / stop ← error category + local goal
```

- 不是“多问几次模型”：必须记录候选父子关系、调用和停止原因
- 编译器反馈是**修复信号**，不是 semantic certificate

---

# 任务粒度决定“成功”究竟意味着什么

| 任务 | 输入 → 输出 | 最低可测信号 | 不能自动推出 |
|---|---|---|---|
| statement formalization | NL 命题 → Lean signature | elaboration / reference alignment | 原文语义忠实 |
| proof formalization | NL 命题+证明 → Lean proof | kernel acceptance | 来源证明忠实 |
| fixed-goal proving | 给定 Lean goal → proof | proof closes | NL→Lean 正确 |
| project formalization | 文档 → Lean project | buildability / provenance | 每个命题无漂移 |

---

# 研究路线：从编译反馈走向长程 artifact 治理

| 工作 | 关键机制 | 本报告借用什么 |
|---|---|---|
| PDA (2024) | first-error process supervision | 不只记录 pass/fail，记录首错与过程 |
| Numina-Lean-Agent (2026) | 通用 coding agent + Lean-LSP MCP | 将工具暴露为可调用 observation |
| M2F (2026) | stage-1 skeleton + stage-2 VeriRefine | 局部 patch 的 accept/revert 合同 |
| LeanMarathon (2026) | blueprint、审查、CI、并行 DAG | 长程状态需有共享 artifact |

来源：[PDA](https://arxiv.org/abs/2406.01940) · [Numina](https://arxiv.org/abs/2601.14027) · [M2F](https://arxiv.org/abs/2602.17016) · [LeanMarathon](https://arxiv.org/abs/2606.05400)

---

# M2F 的关键不是“多 Agent”，而是 VeriRefine

```text
Stage 1: source blocks → skeletons → verify → localized patch → buildable project
Stage 2: fixed signatures → proof plan → local patch → verify → accept / revert
```

接受规则是词典序目标改进：先减少 error，再减少局部 error 或 proof holes。

- 优点：进度单调、trajectory 可审计、失败可恢复
- 限制：论文的公开仓库未给出完整 runtime/prompt；大规模 headline 不等于 matched-budget ablation

---

# M2F 演示交接：一条 NL 如何进入 Lean 回路

**由合作同学展示（约 4 分钟）**

1. NL/source span → 结构化 item 与依赖
2. 生成或固定 declaration skeleton
3. 查看 Lean error/goal，提出 target-local patch
4. `verify → accept/revert`，保留 event、diff、checkpoint

展示材料必须标注：原论文系统 / 本地 M2F-inspired adapter / 外部 run 三者不能混称。

---

# 我们的实验问题：工具如何改变 validity 与修复轨迹？

固定任务面后比较四种实际使用方式：

| 条件 | Lean feedback | 最大修复 | 归因方式 |
|---|---|---:|---|
| C0 Bare LLM | 无 | 1 | 纯生成基线 |
| C1 Codex CLI | 原始 `lake/lean` stderr | 4 | 通用 Agent + 原始反馈 |
| C2 Codex + MCP | 远程 `lean_run_code`（独立片段） | 4 | C1→C2 是受限 MCP execution-observation 增量 |
| C3 外部 M2F | 外部轨迹 | 外部声明 | 系统对照，不做严格因果排名 |

---

# 数据边界：Provisional-36 不是正式 NLLEAN50 分数

- 官方 NLLEAN50-v1 需 **50/50** reference normalization 后才能产生 `public/` 与 evaluator-only `gold/`
- 当前 v4.32 R2：`12 theorem + 5 definition + 19 proof = 36` accepted wrapper
- 其余 14 条是 Lean/Mathlib migration 或 source-module 问题，**不记入模型失败**
- 当前 proof inputs 是 duplicated Lean-context fallback，reference 多为 declaration wrapper

因此：报告 **compile validity / repair cost**；自然语言 faithfulness 统一标为 `UNKNOWN`。

---

# 运行合同：不让 gold 进入模型，也不让 compile 冒充语义

```text
model-visible: task_id + track + NL text + output contract
                         ↓
candidate Lean source → frozen Lean v4.32 compile
                         ↓
evaluator-only: raw output + stderr + usage + checksum + trajectory
```

- 禁止 `sorry / admit / axiom / unsafe`
- C0 直接 Responses API；C1/C2 均为 `gpt-5.5` xhigh Codex
- API 凭据仅留在本机；远端仅接收 candidate 并运行 Lean/MCP

---

# C1 与 C2 的差别是 observation，不是“有没有调用 Lean”

| C1: raw CLI | C2: Lean-LSP MCP |
|---|---|
| 完整 stderr，模型自行定位行列 | 远程执行完整 `import Mathlib` 片段并返回结果 |
| 四次 `check_lean.sh` 硬上限 | 四次 `lean_run_code` 硬上限，禁用外部检索 |
| 适合真实 coding-agent baseline | 跨机不能安全使用本地文件型 LSP 工具；仍可能语义漂移 |

MCP 使用 `lean-lsp-mcp 0.28.1`，SSH stdio 指向同一远端 Lean v4.32 project。

---

# 实测结果：只显示已写入原始 ledger 的数字

{table}

外部 M2F 状态：`{external_status}`。

---

# 如何读这张表：三个不能越过的解释边界

1. C0→C1 同时改变了 reasoning/agent loop/budget，**不是单一组件因果效应**。
2. C1→C2 共享 `gpt-5.5` xhigh 与四轮预算，比较的是 raw CLI 与受限 MCP execution observation。
3. candidate compile pass 只说明 Lean validity；若没有 equivalence/audit，不可称“翻译正确”。

---

# 失败分类比一个总分更有技术价值

```text
syntax / unknown identifier / missing instance / type mismatch
context loss / library mismatch / timeout / budget exhausted
kernel-valid but semantic-unknown
```

汇报时从 raw trajectory 选 2–3 个案例：

- C1：stderr 如何将候选推回可编译形式
- C2：受限 `lean_run_code` 是否比 raw stderr 更可控
- C3：M2F 的 accept/revert 如何避免项目级回归

---

# 方法取舍：没有一种工具同时解决全部层级

| 方法 | 强项 | 主要代价 / 风险 |
|---|---|---|
| Bare LLM | 便宜、易横向比较 | 无环境反馈，语法/API 错误不可修复 |
| Codex CLI | 通用、可从 stderr 迭代 | 反馈非结构化，定位与上下文管理耗预算 |
| Codex + MCP | 受控执行 observation、工具可扩展 | 跨机拓扑、tool policy、环境、调用预算都会成为变量 |
| M2F | project artifact、monotone accept/revert | 工程重、公开复现不完整、预算很大 |

---

# 结论：可信编排比“会生成”更重要

1. Lean kernel 为 validity 提供硬边界，但必须与 faithfulness 分开报告。
2. 通用 Agent 能利用原始 compiler feedback；MCP 的价值在于把受控执行观察纳入轨迹。
3. M2F/LeanMarathon 说明长程 formalization 需要 provenance、checkpoint 与 accept/revert 合同。
4. 下一步：冻结真正的 NLLEAN50、加入 semantic audit，再做 matched-budget MCP/retrieval/memory ablation。

---

# Appendix · 结果复现信息

- Run：`nllea50-v432-provisional36-20260721`
- Lean：`v4.32.0` · Lake：`5.0.0-src+8c9756b`
- MCP：`lean-lsp-mcp 0.28.1` · 外部 search disabled
- 原始证据：task manifest、raw candidate、Codex event JSONL、Lean stdout/stderr、summary CSV/JSON
- 结论级别：**探索性工具评测，不是正式 NLLEAN50 leaderboard**
'''

    notes = '''# 讲稿：探索 Lean 上的 Autoformalization Agent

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
'''
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(deck, encoding="utf-8")
    args.notes.write_text(notes, encoding="utf-8")
    print(json.dumps({"deck": str(args.out), "notes": str(args.notes), "external_m2f": external_status}, ensure_ascii=False))


if __name__ == "__main__":
    main()
