<div class="content" role="main">

<div class="chapter">

# Parsing: text becomes command Syntax

</div>

<div class="section">

## Command-sized parsing

Lean does not first parse a whole file into one giant term. It reads command-sized pieces. For the running declaration, the outer parser recognizes a `def` command, the declaration name, the parameter list, and a right-hand-side term subtree.

</div>

<div class="section">

## Parser categories

Lean parses different phrases with different grammars. A command is parsed in the `command` category, an expression-sized phrase is parsed in the `term` category, and tactic scripts are parsed in the `tactic` category. The local helper `#parseTerm` deliberately asks only the term parser to parse its string.

</div>

<div class="section">

## What the syntax tree keeps

<div class="box">

<div class="term">

**Shape**The tree records that the file contains a declaration command, and that the body contains an infix term.

</div>

<div class="term">

**Positions**Syntax retains enough source-position information for later error messages and editor feedback.

</div>

<div class="term">

**Node kinds**The parser assigns names to syntactic forms, such as the term node kind for multiplication syntax.

</div>

</div>

</div>

<div class="section">

## Notations

Lean's parser is extensible. Earlier commands may add parser rules, and notations are one of the common ways those rules enter the surface language. A notation lets users write a familiar form such as `x * 2` while the parser records an infix syntax node with precedence and associativity.

    def joinDigits (left right : Nat) : Nat :=
      left * 10 + right

    infixl:65 " <+> " => joinDigits

    #parseTerm "1 <+> 2 <+> 3"
    -- term syntax kind: «term_<+>_»

    #eval 1 <+> 2 <+> 3
    -- 123

    #eval 1 <+> (2 <+> 3)
    -- 33

The declaration `infixl:65` adds a term parser rule. The`l` says that repeated uses associate to the left, so`1 <+> 2 <+> 3` is grouped like`(1 <+> 2) <+> 3`. The two evaluations differ because the parser gives elaboration different tree shapes.

<div class="box note">

At this point, `*` is still syntax. Parsing can say that the term has multiplication shape; it cannot yet decide whether the multiplication is for natural numbers, integers, matrices, or some overloaded operation supplied by a typeclass.

</div>

</div>

<div class="section">

## A term parser probe

The local helper from the previous chapter lets us inspect one term subtree directly:

    #parseTerm "x * 2"
    -- term syntax kind: «term_*_»

</div>

<div class="section">

## Macros rewrite Syntax

A macro is another way Lean keeps surface language separate from internal expressions: it rewrites parsed `Syntax` into other `Syntax`. Its shape is conceptually `Syntax -> Syntax`, not `Syntax -> Expr`.

    syntax "twice " term : term

    macro_rules
      | `(twice $x) => `($x + $x)

    #check twice 3
    -- 3 + 3 : Nat

    #eval twice 3
    -- 6

The `syntax` command makes `twice 3` acceptable as a term. The macro rule then expands that term to `3 + 3`. Only after this syntax-level expansion does term elaboration try to produce an `Expr`.

In the rule, the quoted pattern `` `(twice $x) `` matches input syntax, and `$x` is an antiquotation: it stands for the subterm captured by the pattern. The quoted expression on the right constructs the replacement syntax.

</div>

<div class="section">

## What parsing leaves alone

The parser has recognized the grammar of `x * 2`, but it has not decided which multiplication operation is meant, what type the numeral should have, or which local variable the printed name `x` refers to. Those questions belong to elaboration.

</div>

[Previous: Local probes: parsing and expressions](04-local-probes.md)<a href="06-command-elaboration.md" class="next">Next: Command elaboration: declarations change the environment</a>

</div>
