<div class="content" role="main">

<div class="chapter">

# Local probes: parsing and expressions

</div>

<div class="section">

## Helper commands

The file `examples/MonadMapTrace.lean` defines small commands used in the examples. `#parseTerm` asks Lean to parse a string as a term. `#showExpr` elaborates a term and prints the resulting expression. Later examples add commands such as`#assertType` and `#defeq` to demonstrate command elaboration and `MetaM`.

    import Lean

    open Lean Elab Command Term Meta Tactic

    elab "#parseTerm " s:str : command => do
      let input := s.getString
      let env <- getEnv
      match Parser.runParserCategory env `term input with
      | .ok stx => logInfo m!"term syntax kind: {stx.getKind}"
      | .error err => logError err

    elab "#showExpr " t:term : command => do
      liftTermElabM do
        let e <- Term.elabTerm t none
        Term.synthesizeSyntheticMVarsNoPostponing
        let e <- instantiateMVars e
        logInfo m!"{repr e}"

</div>

<div class="section">

## Example probes

    #parseTerm "x * 2"
    -- term syntax kind: «term_*_»

    #showExpr fun (x : Nat) => x * 2
    -- Lean.Expr.lam ...

    #assertType double 3 : Nat
    -- success

    #defeq (Nat.succ 1) =?= 2
    -- defeq

<div class="box note">

The second output is intentionally abbreviated here. Its full form includes multiplication and numeral machinery that later chapters unpack more carefully.

</div>

</div>

<div class="section">

## Run it

    lean examples/MonadMapTrace.lean

<div class="box checkpoint">

The browser page does not evaluate Lean. The examples are checked by the local toolchain, so the displayed Syntax and Expr shapes can be reproduced outside the page.

</div>

</div>

[Previous: The journey of source text](03-source-journey.md)<a href="05-parsing.md" class="next">Next: Parsing: text becomes command Syntax</a>

</div>
