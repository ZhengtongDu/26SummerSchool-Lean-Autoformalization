# Agent Architectures and Causal Attribution

## Compared systems

P0017 (A Minimal Agent), P0022 (Numina-Lean-Agent), P0032 (APOLLO), P0038 (OpenProver), P0018 (LeanMarathon), P0033 (M2F), P0016 (SorryDB agentic baseline) and P0009 (process-driven pipeline) all place a language model around a Lean verifier, but their units and budgets differ. P0017 keeps a single proposer with compiler feedback, memory and optional search. P0022 adds planning, discussion, LeanDex and Blueprint-like project work. APOLLO recursively decomposes proof blocks; OpenProver uses Planner, Workers, Verifiers, Whiteboard and a verified Repository; LeanMarathon uses Blueprinter, Target Reviewer, Worker and Refiner with Git/PR state; M2F performs staged document-to-project formalization and strict local patch acceptance.

## State/action/tool comparison

The common state should be normalized to:

`goal + source context + formal candidate + compiler/semantic observations + retrieved items + memory + remaining budgets`.

Actions include generate/rewrite, retrieve, compile, inspect goal, split subgoal, write/read memory, ask reviewer and stop. Existing papers expose different subsets. P0017 and P0016 expose compiler feedback but no persistent cross-task patch memory. P0038 and P0018 expose persistent repository/blueprint memory but do not quantify its marginal value. P0022 exposes retrieval and discussion but has no matched component ablation. P0033 has an explicit verifier acceptance rule but not a public full agent implementation. This heterogeneity explains why headline solve rates cannot be ranked.

## Evidence for components

P0017 reports compiler feedback as the largest ablation gain and memory as the second, with retrieval smaller; P0016 reports a jump from single-shot/pass@32 to 16-step feedback, but search adds only a small and non-nested gain. P0032 demonstrates useful block decomposition, while P0019 demonstrates recursively extracted subgoals. P0038 and P0018 show that long-horizon memory and parallel work can produce large artifacts, but their experiments do not isolate topology from base model, tokens or wall-clock. P0022's 12/12 Putnam result is a high-budget showcase, not causal evidence (E025, E030, E034).

P0014 is an additional strong foil for memory/retrieval: its planner/refactorer/debugger loop and objective-aware strategy bank already expose a reusable external memory with version and cost metadata. Any P10 memory or retrieval factor must include a simplified P0014-style metadata condition or explain why the task does not permit it.

## Required causal design

The minimal factorial is a single-agent iterative baseline plus switches for retrieval, memory, reviewer/critic and parallelism. All variants must share:

- base model and exact endpoint;
- temperature, sampling and retry policy;
- total output/input token budget;
- maximum compiler and tool calls;
- wall-clock cap and parallelism accounting;
- Lean/Mathlib revision and task manifest.

Report both per-task pass and cost. Log every trajectory, repeated query, invalid tool call, error loop, memory read/write, reviewer decision and stopping failure. Analyze paired success sets, not just aggregate means. A component is useful only if its paired effect survives budget matching and semantic audit.

## Strongest objections

The strongest reviewer objection to P10 is that it is “just a benchmark” or a replication of A Minimal Agent/OpenProver. The answer must be a released causal protocol with negative results and a stronger contract, not another agent topology. The second objection is that a cheaper minimal agent can win simply by receiving more effective tokens; hence token and compiler budgets must be first-class treatments. The third is that fixed formal targets hide statement drift; P0011/P0036 semantic cells must be attached to autoformalization tasks.

## Decision

P10 is the recommended main project only as *Causal Evaluation of Lean Agents Under Fixed Budgets*. P06 is a secondary factor (verified cross-task patch memory), not a standalone generic memory system. P09 is stopped because M2F and LeanMarathon already demonstrate repository coherence capabilities without a clean independent scientific endpoint.
