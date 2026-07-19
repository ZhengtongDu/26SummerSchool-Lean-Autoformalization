<div class="content" role="main">

<div class="chapter">

# Important objects: Syntax, terms, environments, and Expr

</div>

<div class="section">

## A fixed example

The notes reuse one small declaration. In this chapter, the point is only to name its pieces.

    def double (x : Nat) := x * 2

The whole line is a command. The parameter `x : Nat`gives the body a local variable, and the right-hand side`x * 2` is the term whose meaning must be found.

<div class="box">

<div class="term">

**Command**`def double ...` asks Lean to extend the environment with a new declaration.

</div>

<div class="term">

**Term**`x * 2` is the expression-bearing body whose meaning must be worked out while `x : Nat` is in scope.

</div>

<div class="term">

**Syntax**Before elaboration, both command and term are still parsed syntax: structured source text with positions and node kinds.

</div>

</div>

</div>

<div class="section">

## Syntax

`Syntax` is parsed source, not elaborated meaning. It keeps the shape Lean saw in the file: atoms, identifiers, node kinds, source positions, and subtrees. For the running example, the command parser sees a definition command, and inside it the term parser sees an infix term for `x * 2`.

    -- Init/Prelude.lean, selected source from Lean 4.28.0-rc1
    abbrev SyntaxNodeKind := Name

    inductive Syntax.Preresolved where
      | namespace (ns : Name)
      | decl (n : Name) (fields : List String)

    inductive Syntax where
      | missing : Syntax
      | node
          (info : SourceInfo)
          (kind : SyntaxNodeKind)
          (args : Array Syntax) : Syntax
      | atom
          (info : SourceInfo)
          (val : String) : Syntax
      | ident
          (info : SourceInfo)
          (rawVal : Substring.Raw)
          (val : Name)
          (preresolved : List Syntax.Preresolved) : Syntax

The four constructors separate tree structure from leaves. `node` is the recursive case: it has a source-info field, a node kind such as `«term_*_»`, and an array of child syntax. `atom` stores non-identifier tokens such as keywords, delimiters, punctuation, and literals. `ident`stores an identifier with both the raw source substring and the parsed name; the `preresolved` field is used by quoted syntax and hygienic macro expansion. `missing` is used for absent pieces, for example after a parse error or an out-of-bounds syntax projection.

<div class="box">

<div class="term">

**What Syntax knows**The text has the grammar shape of a command or term. For`x * 2`, the parser can report a node kind such as`«term_*_»`.

</div>

<div class="term">

**What Syntax does not know**It has not resolved `*`, inferred the type of`2`, looked up `x` in the local context, or proved that the expression is type-correct.

</div>

</div>

</div>

<div class="section">

## Environment

The environment is Lean's global table of declarations and supporting compiler data. It is what lets the name `Nat`mean the natural-number type rather than just three characters in the source file.

<div class="box">

<div class="term">

**Before the command**The environment already contains imported declarations such as`Nat` and the constants used by its operations.

</div>

<div class="term">

**After the command**The environment also contains `double`, with a type and a value represented internally as `Expr`.

</div>

</div>

</div>

<div class="section">

## Terms

A term is a piece of Lean syntax that is supposed to denote something: a value, a type, or a proof. The annotation `Nat`, the body`x * 2`, and propositions such as`p -> p` are all terms.

<div class="box note">

In these notes, "term" means the source-language phrase before it has been converted into Lean's internal expression datatype.

</div>

</div>

<div class="section">

## Expr

`Expr` is Lean's core language after elaboration: a typed lambda calculus with constants, applications, lambdas, bound variables, universes, and dependent function types. It is not a pretty version of the source text. It is the representation Lean can type check, reduce, compare, and store.

    -- Schematic shape for the value of double:
    Lean.Expr.lam
      `x
      (Lean.Expr.const `Nat [])
      (Lean.Expr.app
        (Lean.Expr.app (... multiplication constant ...) (Lean.Expr.bvar 0))
        (Lean.Expr.lit (Lean.Literal.natVal 2)))
      Lean.BinderInfo.default

The source name `x` is useful to humans, but the body refers to the binder structurally. That is why the skeleton contains`Expr.bvar 0`. The multiplication and numeral also become expression structure: applications of constants, literals, and instance arguments. This is the lambda-calculus view with Lean's constants and elaborated notation added on top.

</div>

[Previous: Preliminary: monad transformers](01-monad-transformers.md)<a href="03-source-journey.md" class="next">Next: The journey of source text</a>

</div>
