<div class="content" role="main">

<div class="chapter">

# Term elaboration: Syntax becomes Expr

</div>

<div class="section">

## The main crossing

The parser knows that `x * 2` has infix term syntax.`TermElabM` determines the internal expression that this syntax denotes in the current environment and local context. In the running declaration, that local context contains `x : Nat`.

</div>

<div class="section">

## The shape of a term elaborator

A term elaborator consumes syntax from the `term` category and returns an `Expr`. It also receives an optional expected type, because surrounding syntax often tells Lean what kind of expression is needed.

    -- Schematic shape:
    Syntax -> Option Expr -> TermElabM Expr

The expected type is why elaboration is not just parsing with more names. In `def double (x : Nat) := x * 2`, the parameter type gives the body useful pressure: `x` is known to be a`Nat`, so the overloaded multiplication and numeral can be resolved in that context.

</div>

<div class="section">

## What changes during elaboration

<div class="box">

<div class="term">

**Input**Term `Syntax` for `x * 2`.

</div>

<div class="term">

**Work**Look up `x` in the local context, resolve`*`, infer that the numeral `2` should be a`Nat`, insert implicit and instance arguments, and solve postponed constraints.

</div>

<div class="term">

**Output**An application-shaped `Lean.Expr` for the body. The declaration value wraps that body in a lambda for the parameter`x`.

</div>

</div>

</div>

<div class="section">

## A term elaborator that checks its input

This example defines a new term form. The syntax`checkedNat t` accepts a term only if it can elaborate as a`Nat`, and then returns the elaborated expression.

    elab "checkedNat " t:term : term => do
      Term.elabTermEnsuringType t (mkConst ``Nat)

    #check checkedNat (1 + 2)
    -- 1 + 2 : Nat

    #eval checkedNat (1 + 2)
    -- 3

The parser only sees a custom term form with a subterm. The elaborator decides what that form means by calling`elabTermEnsuringType`. The result is already an`Expr`; no later parser step is involved.

</div>

<div class="section">

## Local variables before and after abstraction

While the body `x * 2` is being elaborated under a local context, the occurrence of `x` is represented as a free variable expression pointing into that local context. When the final declaration value is built, the parameter is abstracted into a lambda, and occurrences in the lambda body become bound-variable references.

    -- Schematic body while elaborating under x : Nat:
    Lean.Expr.app
      (Lean.Expr.app (... multiplication constant ...) (Lean.Expr.fvar ...))
      (Lean.Expr.lit (Lean.Literal.natVal 2))

    -- Schematic declaration value after abstraction:
    Lean.Expr.lam
      `x
      (Lean.Expr.const `Nat [])
      (... body using Lean.Expr.bvar 0 ...)
      Lean.BinderInfo.default

</div>

<div class="section">

## Expression skeleton

    -- Schematic declaration body, ignoring instance arguments:
    Lean.Expr.app
      (Lean.Expr.app
        (... multiplication constant ...)
        (Lean.Expr.bvar 0))
      (Lean.Expr.lit (Lean.Literal.natVal 2))

The full printed expression includes constants such as`HMul.hMul`, `OfNat.ofNat`, and the instances that justify using them for `Nat`. That is why the displayed body above is only schematic.

</div>

[Previous: Command elaboration: declarations change the environment](06-command-elaboration.md)<a href="08-meta-core.md" class="next">Next: MetaM and CoreM: services used by the elaborator</a>

</div>
