# AST, Sketch and Intermediate Representation

## Evidence boundary

Full-read evidence comes from P0011, P0036, P0033, P0019 and the representation details in P0028/P0041. Editable Proof Sketch is a concurrent-work lead from the existing ReadPaper note, not a newly audited primary PDF in this pass; it is therefore a collision warning, not a quantitative source.

## Representation ladder

The relevant design choices form a ladder:

`raw Lean text -> span-local text patch -> syntax/TSyntax -> typed JSON sketch -> elaborated metavariable skeleton -> verified project patch`.

P0011 shows that raw text generation is fragile under harmless paraphrase: unknown identifiers, syntax and elaboration failures dominate different datasets (Section 4, Tables 2-3). P0036's SAF makes the intermediate representation explicit (`imports`, `opens`, objects, hypotheses and conclusion) and uses a deterministic translator; its first retry gives most of the type-correctness gain, but semantic turnover remains. P0033's M2F uses provenance-linked file/declaration structures and a strict local accept/revert objective, while P0019 extracts self-contained subgoals and assembles verified proof pieces. These are not interchangeable IRs: one represents a statement, one a file/project edit, and one a proof subgoal.

## What is actually novel

The original P02 pitch (“a typed sketch is better than raw text”) is not enough. SAF already demonstrates a typed JSON statement IR; M2F demonstrates structured project edits; editable-sketch work is a direct concurrent warning. The defensible question is causal and narrow:

> At equal model, token and compiler budgets, which representation moves which error stratum, and does it preserve semantic faithfulness?

The unit of analysis must be an edit or hole with a precondition/postcondition, not an untyped string. Candidate actions should include `fill_hole`, `add_import`, `bind_identifier`, `replace_type`, and `rewrite_conclusion`; every action must serialize to a canonical AST/TSyntax form and be rejected if it changes protected source spans.

## Evaluation contract

For each candidate, record parser status, elaborator status, semantic relation to the source, proofability under a fixed prover, edit locality, number of compiler calls, and tokens. Use P0011's paired rules and P0036's TS/SO/TO/BF matrix, but repair their weaknesses: source-group split, expert labels, a held-out calibration set, exact Lean/Mathlib pins and an `unknown` label for incomplete equivalence checks. A short statement can be represented by both raw text and typed sketch so the same model and prompt family are paired.

## Failure taxonomy

1. **Serialization failure:** malformed text/AST or lost binder/namespace.
2. **API failure:** unknown identifier, import or typeclass mismatch.
3. **Elaboration failure:** syntax is plausible but Lean cannot infer the intended type.
4. **Semantic drift:** compiles but changes quantifier, hypothesis, polarity or domain.
5. **Proofability drift:** faithful statement becomes harder for the fixed prover.
6. **Locality failure:** patch touches unrelated declarations or violates protected spans.
7. **Version failure:** representation assumes a different Lean/Mathlib API.

P0036's transition table is particularly useful: it tells whether a representation rescues TO, creates SO, or changes both. A single “elaboration success” number cannot distinguish these cases.

## Pilot implication

Use a 200-item subset from Lean-GAP's 430 reviewed statements, with an additional 100 paired P0011 paraphrase cases. Compare raw-text, grammar-constrained text, JSON sketch and typed-hole sketch. Keep the same base model, temperature, 8k output-token cap, 40 compiler calls and 72-hour wall-clock cap. The go condition is at least +8 percentage points TS or a 20% reduction in compiler calls with no more than two percentage points loss in expert faithfulness; otherwise classify the representation as a negative result. This is the representation pilot in P01, not a new general autoformalizer.
