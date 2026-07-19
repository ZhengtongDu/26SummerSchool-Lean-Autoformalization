<div class="content" role="main">

<div class="chapter">

# Command elaboration: declarations change the environment

</div>

<div class="section">

## Commands are top-level actions

A Lean file is processed as a sequence of commands. Some commands declare new constants, such as `def`, `theorem`, and `inductive`. Other commands inspect the current state, such as `#check` and `#eval`. In both cases the parser has only produced command `Syntax`; command elaboration gives that syntax an effect.

<div class="box">

<div class="term">

**Input**A command syntax node, such as a parsed declaration.

</div>

<div class="term">

**Computation**A `CommandElabM` action that can log messages, read or update the environment, inspect options, throw errors, and call term elaboration when the command contains terms.

</div>

<div class="term">

**Result**The direct return type is `Unit`. The useful result is the effect: a new declaration, a message, or a failure.

</div>

</div>

</div>

<div class="section">

## Command elaborators are effectful handlers

A command elaborator is morally a function from command syntax to an effectful action:

    -- Schematic shape:
    Syntax -> CommandElabM Unit

The return type is `Unit` because the result of a command is its effect on the surrounding compiler state. A declaration command may add `double` to the environment. An inspection command such as `#check double` may leave the environment unchanged and add an informational message instead.

</div>

<div class="section">

## A small command elaborator

This command checks that a term can be elaborated at an expected type. It begins as a command, but it crosses into term elaboration for the two pieces of term syntax.

    elab "#assertType " termStx:term " : " typeStx:term : command => do
      liftTermElabM do
        let expected <- Term.elabType typeStx
        discard <| Term.elabTermEnsuringType termStx expected
        Term.synthesizeSyntheticMVarsNoPostponing
        logInfo "success"

    #assertType double 3 : Nat
    -- success

The command layer owns the outer form `#assertType ...`. The call to `liftTermElabM` is the explicit handoff: the command elaborator asks term elaboration to turn `Nat` and`double 3` into expressions and to check that the latter has the former as its type.

</div>

<div class="section">

## The declaration handoff

In `def double (x : Nat) := x * 2`,`CommandElabM` owns the `def`, the declaration name, modifiers, attributes, namespace-sensitive name resolution, and the final environment update. It asks `TermElabM` to elaborate the parameter type `Nat` and the body`x * 2`. During that body elaboration, the local context contains `x : Nat`. When the work succeeds, the declaration value is stored in the environment as an`Expr`.

</div>

<div class="section">

## Macros before command handlers

Commands can also be macro-expanded. The command elaboration loop first gives command macros a chance to rewrite the current command syntax. If a macro applies, Lean elaborates the rewritten command syntax. If no macro applies, Lean chooses a registered command elaborator for the syntax node kind.

</div>

[Previous: Parsing: text becomes command Syntax](05-parsing.md)<a href="07-term-elaboration.md" class="next">Next: Term elaboration: Syntax becomes Expr</a>

</div>
