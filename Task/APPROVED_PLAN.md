# Approved Plan

批准日期：2026-07-17。

1. 将原研究目录按 `Context / Experiment / Paper / Archive` 职责迁移，
   保存迁移前 checksum 和路径映射。
2. 以 Process-Driven Autoformalization、FormalAlign、Signal-Coverage/SAF、FormalRx、
   A Minimal Agent、Mechanic、Numina-Lean-Agent、OpenProver 为八篇主线；APOLLO 与
   LeanMarathon 作为长程系统侧栏，形成带图综述。
3. 实现 provider-neutral 的离线 Agent harness，完整保存 Lean 报错和 trajectory。
4. 建立 12 条 Lean core 任务及 P00 one-shot / compiler-feedback fixture 回放。
5. 交付 diagnostics、repair loop、semantic drift、trajectory viewer 四个 Demo。
6. 本轮不调用真实模型 API；所有结果只用于工程验收，不作为经验结论。
