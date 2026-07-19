# Verifier Feedback and Repair

## Signal hierarchy

The papers expose a hierarchy of feedback:

1. final kernel pass/fail (P0009, P0038);
2. first compiler error and source location (P0009, P0031, P0032);
3. typed local goal/subgoal (P0031, P0032, P0019);
4. proof/project verifier objective with accept/revert (P0033);
5. semantic judge, probe or source audit (P0010, P0035, P0036, P0041, P0018).

Higher-resolution feedback can improve repair while still being semantically wrong. P0036 shows feedback rescues type-only cases but creates semantic-only turnover. P0018 shows CI and zero `sorry` can certify a meaningless unit-distance formalization. Therefore compiler feedback is a repair signal, never a faithfulness certificate (E001, E012, E036).

## Repair units and assumptions

P0009 filters/processes autoformalization data; P0031 APRIL trains on synthetic mutation plus diagnostics; P0032 APOLLO repairs blocks and recursively invokes an LLM; P0019 Mechanic extracts self-contained subgoals; P0038 OpenProver assigns verified worker tasks. P0016 SorryDB fills one real repository hole, and P0017's single agent iterates whole proof candidates. M2F's VeriRefine accepts a localized edit only when a lexicographic verifier objective improves. These methods assume different failure distributions: synthetic mutations, benchmark proof gaps, real `sorry` holes, or research-project defects.

## Shared negative evidence

- Synthetic mutation transfer is unproven (P0031).
- Search can hallucinate an unavailable lemma and hurt a real hole (P0016).
- Recursive subgoal extraction can produce an unprovable or semantically incomplete subgoal (P0019).
- More calls are not equal to more information; reported budgets are not matched (P0016/P0017/P0032).
- A final verifier can accept a formally valid but source-incoherent target (P0018).

These failures should be recorded separately as syntax/type, wrong premise, wrong strategy, missing library, semantic drift, version drift, context loss, timeout, budget exhaustion and stopping failure.

## Verifier-aware repair contract

Every repair trajectory should contain: original source hash; protected statement/proof intent; candidate patch; compiler errors and goal state; semantic/intent check; retrieval queries; memory accesses; accept/reject reason; counters for tokens, compiler calls, tool calls, wall time and dollars. The semantic check can be a cascade: cheap syntax/API checks, calibrated classifier, bounded proof probes, then expert review for a sample. `unknown` is preferable to false certainty.

## Project implications

P01 is no-go as generic compiler repair because APOLLO, Mechanic, APRIL and M2F occupy that space. A representation/locality comparison remains viable. P04 should select statements only after a faithfulness gate. P05 should treat compiler error class and recent retrieval yield as routing observations. P10 should report whether a component changes the semantic state, not only whether Lean eventually compiles.
