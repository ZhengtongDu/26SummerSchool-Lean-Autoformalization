# Project Context

本项目研究自然语言数学内容到 Lean 的自动形式化，包含 statement/definition formalization
以及 NL proof 到 Lean statement + proof。当前主线是先固定 `NLLEAN50-v1`，再在统一模型、
环境和预算下判断 compiler feedback、structured representation、retrieval 和 semantic
reviewer 分别修复什么错误、引入什么风险。当前 50 条 candidate locator 已固定并通过结构校验，
但 `candidate_reference` 仍不是 ground truth：必须先在目标环境编译并通过两名 human reviewer。

评测层级必须分开：parse、elaboration、typecheck、kernel acceptance、statement
faithfulness、definition faithfulness、proof faithfulness、proofability、repository
correctness。P00 只证明离线 harness 可回放，不提供模型能力证据。`NLLEAN50-v1` 当前仍是
candidate construction；P01–P03 继续 deferred，不与数据冻结并行启动。

当前 candidate 的 theorem track 覆盖 10 个领域，definition track 覆盖 5 个领域。proof track
保留 25 个互不重复的 NL proof locator，其中 6 个对齐到论文 proof 的 `internal_step`；这些条目
是显式 review 风险，不是自动接受项。命题类型含 `answer(sorry)` 的来源已从候选中排除。

防泄露采用风险管理而不是绝对声明：分别记录 exact NL-Lean pair 的首次公开日、来源文档
公开日和数学内容的已知历史。即使 pair 在 2026 年发布，经典数学内容仍可能处于模型训练语料中。
