# Project Context

本项目研究自然语言数学命题到 Lean theorem statement 的自动形式化。当前核心问题不是
构造角色更多的 Agent，而是在统一模型、环境和预算下判断 compiler feedback、structured
representation、retrieval 和 semantic reviewer 分别修复什么错误、引入什么风险。

评测层级必须分开：parse、elaboration、typecheck、kernel acceptance、semantic
faithfulness、proofability、repository correctness。当前最小闭环只比较 one-shot 与
compiler-feedback retry，并保存完整 trajectory；P01–P03 是后续扩展，不并行启动。
