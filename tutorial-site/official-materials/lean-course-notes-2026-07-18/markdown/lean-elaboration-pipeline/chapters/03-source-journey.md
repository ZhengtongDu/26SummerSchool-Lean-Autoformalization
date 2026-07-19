<div class="content" role="main">

<div class="chapter">

# The journey of source text

</div>

<div class="section">

## The trace

<div class="box trace-list">

<div class="term">

**1. Source text****String / file contents**  
Lean has characters. double, Nat, x, \*, and 2 are not resolved names or constants yet.

</div>

<div class="term">

**2. Parsed command****Syntax**  
The parser recognizes a definition command and a term subtree. Syntax records shape and source positions.

</div>

<div class="term">

**3. Command elaboration****Environment action**  
The command layer owns the declaration boundary and decides that the right-hand side must be term-elaborated.

</div>

<div class="term">

**4. Term elaboration****Expr candidate**  
The term layer elaborates the body x \* 2 using expected types and a local context containing x : Nat.

</div>

<div class="term">

**5. Meta services****Solved constraints**  
MetaM infers types, solves metavariables, checks definitional equality, and performs reductions.

</div>

<div class="term">

**6. Declaration value****Lean.Expr**  
The final declaration value is stored as an Expr built from constructors such as lam, app, const, bvar, and lit.

</div>

</div>

</div>

[Previous: Important objects: Syntax, terms, environments, and Expr](02-core-objects.md)<a href="04-local-probes.md" class="next">Next: Local probes: parsing and expressions</a>

</div>
