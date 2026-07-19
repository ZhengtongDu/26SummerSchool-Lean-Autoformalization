<div class="content" role="main">

<div class="chapter">

# Wrapping up: what lies beyond this path

</div>

<div class="section">

## The path we followed

We have followed one narrow but important route through Lean. Source text is parsed into `Syntax`. Command elaboration decides what kind of top-level action that syntax represents. Term elaboration turns term syntax into `Expr`, using `MetaM` for type inference, metavariables, unification, reduction, and local-context reasoning. `CoreM` supplies the shared compiler context underneath those operations.

The result is not merely a prettier syntax tree. An `Expr`has resolved constants, inserted implicit arguments, explicit binders, universe levels, applications, lambdas, metavariables if any remain, and local or bound variable references. This is the object that can be checked against Lean's type theory.

</div>

<div class="section">

## What we did not cover

<div class="box">

<div class="term">

**Kernel checking**Elaborators build expressions, but the kernel is the trusted checker. Start from a completed declaration and ask what still has to be verified: the declared type, the value expression, universe levels, binder scopes, and definitional equality. Elaboration may use search and heuristics, but the kernel receives explicit objects that must check. For more context, see the [kernel discussion in the Lean manual](https://lean-lang.org/doc/reference/latest/Elaboration-and-Compilation/).

</div>

<div class="term">

**Typeclass search**We treated instance synthesis as a service used during elaboration. Its search procedure, priorities, local instances, and failure modes deserve their own discussion. Look for the instance metavariables created by overloaded numerals, arithmetic notation, coercions, and local instances; then ask which parts of the expected type, local context, and environment make the instance problem solvable. For a focused algorithmic account, read [Tabled Typeclass Resolution](https://arxiv.org/abs/2001.04301).

</div>

<div class="term">

**Equation compilation**Pattern matching, recursive definitions, termination checking, and generated auxiliary declarations sit beyond the simple `x * 2` example. Compare a one-line definition with a pattern-matching definition, then add recursion; the interesting issues are how patterns become case splits, how auxiliary declarations are generated, and how Lean justifies termination. Jesper Cockx's thesis [Dependent pattern matching and proof-relevant unification](https://jesper.sikanda.be/files/thesis-final-digital.pdf) is a good deeper reference.

</div>

<div class="term">

**Environment extensions**Attributes, scoped extensions, persistent environment extensions, and imported data explain how Lean remembers more than ordinary constants. This is where notation, simplifier rules, scoped data, and imported extension state show how one command changes what later commands can see without merely adding another declaration. The [attributes chapter of the Lean manual](https://lean-lang.org/doc/reference/latest/Attributes/) is a useful entry point because many extensions are exposed to users through attributes.

</div>

<div class="term">

**Pretty printing**Delaboration moves in the reverse direction: from internal `Expr` toward readable syntax for goals, errors, hovers, and generated output. It is not parsing in reverse: Lean must choose names, hide implicit arguments, use notation, and avoid printing something misleading. The metaprogramming book's [pretty-printing chapter](https://leanprover-community.github.io/lean4-metaprogramming-book/extra/03_pretty-printing.html) gives a concrete path into delaborators and unexpanders.

</div>

<div class="term">

**Editor requests**Hovers, completions, diagnostics, and goal views use server-side request machinery. They reuse elaboration results and stored frontend state rather than forming a separate source-to-Expr pipeline. A useful exercise is to ask which part of the source has already been parsed, elaborated, and recorded when an editor feature answers. The [info-tree discussion in the Lean manual](https://lean-lang.org/doc/reference/latest/Elaboration-and-Compilation/) explains the side data that makes these interactions possible.

</div>

<div class="term">

**Simplification**The simplifier works after expressions exist. It has its own state for rewrite rules, caches, congruence reasoning, discharge procedures, and tracing. Its input is already an `Expr`; its work is to transform that expression in a controlled way using the rules and procedures available at that point. The [simplifier chapter of the Lean manual](https://lean-lang.org/doc/reference/latest/The-Simplifier/) is the natural next stop.

</div>

<div class="term">

**Code generation**For executable definitions, there is more work after elaboration: compilation to lower-level intermediate forms and eventually executable code. That is a different story from producing the kernel expression. Compare the kernel expression with executable code: the kernel cares about type-theoretic correctness, while the compiler later cares about evaluable definitions, erasure of proof-irrelevant data, recursion schemes, and lower-level representations. For the runtime side of that story, see the [run-time code chapter of the Lean manual](https://lean-lang.org/doc/reference/latest/Run-Time-Code/).

</div>

</div>

</div>

<div class="section">

## How to keep using the monad map

The map is most useful when read as a capability guide. If a computation runs in `TermElabM`, it can use term elaboration state and also call into `MetaM` and `CoreM` services. If a dotted arrow appears, look for the explicit runner and ask what context or state must be supplied.

Avoid reading the map as a timeline. `MetaM` and `CoreM` are not later compiler phases after term elaboration. They are services used while elaboration is happening. The better question is: what information is available here, what mutable state can change, and what kind of object is this computation trying to produce?

</div>

<div class="section">

## Good next experiments

- Modify `#showExpr` so it prints both the inferred type and the final instantiated expression.
- Write a small command elaborator that elaborates two terms and compares their types.
- Write a term elaborator that creates a metavariable explicitly, adds constraints, and prints the result before and after `instantiateMVars`.
- Inspect a proof written with tactics and compare the goal-state steps with the final proof expression.
- Follow one error message backward: ask which layer had enough information to report it, and which object it was inspecting.

</div>

[Previous: TacticM: proof goals as elaboration state](09-tactic.md)<a href="../../lean-elaboration-pipeline.md" class="next">Back to contents</a>

</div>
