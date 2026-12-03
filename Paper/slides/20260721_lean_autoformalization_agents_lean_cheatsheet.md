# Lean 技术讲解卡：20 分钟汇报备用

## 1. Lean 到底检查了什么？

以一个候选 `.lean` 文件为例，`lake env lean Candidate.lean` 把它放进**当前项目的依赖、Mathlib 版本与 Lean toolchain**中检查。不要把它理解为“只运行一个编译器命令”。可按四层解释：

1. **Parser**：字符是否能组成 Lean 语法树，例如括号、`:=`、`∀` 的位置是否正确。
2. **Elaborator**：把人写的表面语法补成明确的内部项。它会解析名称、插入隐式参数、执行类型推断和 typeclass inference。`unknown identifier`、`failed to synthesize instance`、universe metavariable 通常是这一层的信号。
3. **Type checker**：检查每个内部项确实具有声明所要求的类型；例如一个函数需要 `Nat → Nat`，却提供了 `Nat`，就会产生 type mismatch。
4. **Kernel**：最小可信核心复查最终证明项是否遵守 Lean 的推理规则。它给的是形式有效性（validity）的硬边界。

一句话：**elaboration 主要解决“你写的 Lean 到底是什么意思”，kernel 解决“这个明确的形式项是否被接受”。**

## 2. 为什么 `compile pass ≠ 翻译正确`？

自然语言“每个图都存在一个轻子集”可能被候选悄悄改成“某个图存在一个集合”，或丢掉常数/量词/域假设；两个版本都可能通过 Lean。Kernel 只保证候选形式项自洽，不知道它是否等价于原始自然语言。

本实验因此分开报告：

| 标签 | 可由本实验自动得到？ | 含义 |
|---|---|---|
| `candidate emitted` | 是 | 模型返回了非空 Lean 源 |
| `Lean validity` | 是 | 在冻结 v4.32 项目中通过 `lake env lean` |
| `faithfulness` | 否，当前为 `UNKNOWN` | NL 与 Lean 命题/证明是否等价或忠实 |

另外，`sorry` 在 Lean 中常表现为 warning 或引入公理式占位，而非普通 syntax error；所以 runner 显式禁止 `sorry / admit / axiom / unsafe`，不能只看进程退出码。

## 3. C1 为什么可称为“通用 Agent + 原始 Lean CLI”？

它的动作空间只有读写 task workspace 和运行 `check_lean.sh`；脚本最多四次把 `Candidate.lean` 发送到远端，执行：

```text
cd /root/guangxuan && /root/.elan/bin/lake env lean Candidate.lean
```

返回给模型的是 stdout/stderr。模型自行从行号、错误类别和上下文推断下一次修改。因此 C1 测试的是：**一般 coding agent 能否把 unstructured compiler output 变成修复动作**。

## 4. C2 为什么不是“又跑了一次 C1”？

Lean-LSP 把正在编辑的文档变成可查询状态。MCP over stdio 只负责让 agent 调工具；关键 observation 是：

- `lean_diagnostic_messages`：结构化错误位置与消息；
- `lean_goal` / `lean_term_goal`：某个 tactic 位置当前要证明的目标；
- `lean_hover_info`：标识符的实际类型、定义位置和文档；
- `lean_run_code`：在**同一 Lean project**内测试小片段。

所以 C2 的潜在增益不是“模型更强”，而是减少模型从长 stderr 中恢复文件状态的成本。它的实验前提更严格：LSP 必须真的启动同一个项目的 `lake`；MCP transport 或 PATH 失败必须标为 controller/preflight，不能冒充 Lean failure。

## 5. 现场可用的 45 秒示例

> 自然语言：对每个自然数 `n`，`n + 0 = n`。

```lean
import Mathlib
example : ∀ n : Nat, n + 0 = n := by
  intro n
  simp
```

这里 parser 读到 `∀` 与 `:= by`；elaborator 知道 `n : Nat`、找到 `Nat` 的加法与 `simp` lemma；type checker 确认结论类型；kernel 最终检查 `simp` 展开的证明项。若把 `Nat` 忘掉，Lean 可能需要从上下文推断；若写了不存在的 lemma，就会出现 identifier/namespace diagnostic。

## 6. 对本次 checkpoint 的正确表述

- C0 是完整 36 条的一次生成基线；controller 未产出候选和 Lean 编译失败必须分开计数。
- C1 仍是进行中的 theorem 子集，不能与 C0 的 36 条算成最终胜负。
- C2 的早期候选没有成功的 LSP observation，因此是 `MCP preflight`，不进入 C1→C2 比较。
- M2F 是外部系统级对照；即使导入了结果，也不声称其优于 C0–C2 的单变量因果结论。
