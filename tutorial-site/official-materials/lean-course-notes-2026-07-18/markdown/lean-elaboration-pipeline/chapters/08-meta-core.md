<div class="content" role="main">

<div class="chapter">

# MetaM and CoreM: services used by the elaborator

</div>

<div class="section">

## `MetaM`: reasoning about expressions

`MetaM` is where Lean keeps the metavariable context and the operations that depend on it. A metavariable may be a hole in a partially built expression, or it may represent a proof goal. The same mechanism supports type inference, overloaded operations, implicit arguments, and tactic goals.

<div class="box">

<div class="term">

**Infer**Compute the type of an expression with operations such as`inferType`.

</div>

<div class="term">

**Compare**Check definitional equality with operations such as`isDefEq`, possibly assigning metavariables.

</div>

<div class="term">

**Construct**Build applications while letting Lean fill implicit arguments, for example with `mkAppM`.

</div>

</div>

</div>

<div class="section">

## Metavariables: typed placeholders

A metavariable is a placeholder inside an expression. It is not a source-level variable like `x` in `fun x => x`. It is an internal expression node of the form `Expr.mvar ?m`, together with an entry in the metavariable context saying what type the placeholder must have and which local variables are in scope around it. Later, unification, typeclass search, tactic execution, or elaboration itself may assign that placeholder an actual expression.

Metavariables are needed because elaboration is not a left-to-right translation where every missing piece is known immediately. Lean often has to build a partial expression, collect constraints from nearby syntax and expected types, and then fill the holes once enough information has arrived.

<div class="box">

<div class="term">

**Implicit arguments**In `List.nil`, the element type is not written. Lean can start with something like `@List.nil ?α`. If the expected type is `List Nat`, the metavariable`?α` is assigned `Nat`.

</div>

<div class="term">

**Expected types**In `(fun x => x) : Nat -> Nat`, the binder type for `x` is not written in the lambda. The expected function type supplies a constraint, so the placeholder for`x`'s type can be filled with `Nat`.

</div>

<div class="term">

**Overloaded syntax**In `(1 + 2 : Nat)`, numerals and `+` are overloaded. Lean can postpone the exact instances while it learns that the surrounding type is `Nat`, then solve the remaining placeholders accordingly.

</div>

<div class="term">

**Holes and tactics**In `example : 1 = 1 := by rfl`, the proof starts as a metavariable whose target is `1 = 1`. The tactic proves the target by assigning that metavariable a proof expression.

</div>

</div>

</div>

<div class="section">

## Resolving metavariables by unification

Resolving a metavariable means assigning it an expression in the metavariable context. The assignment is not just a textual substitution. Lean checks that the assigned expression has the right type, does not create a circular definition, and only refers to local variables that are available where the metavariable was created.

The main engine behind many such assignments is unification, exposed in metaprograms through operations such as `isDefEq`. Given two expressions that should be definitionally equal, Lean reduces and compares them. If one side contains an unsolved metavariable, the comparison may solve it.

    -- Schematic trace, not surface syntax:
    ?α : Type

    @List.nil ?α : List ?α
    expected type: List Nat

    isDefEq (List ?α) (List Nat)
    -- solves ?α := Nat

    instantiateMVars (@List.nil ?α)
    -- @List.nil Nat

<div class="box">

<div class="term">

**From an argument**Elaborating `id 3` can start as `@id ?α 3`. Since `3` has type `Nat`, the argument type forces `?α := Nat`.

</div>

<div class="term">

**From an annotation**Elaborating `([] : List Nat)` compares the inferred type `List ?α` with the expected type `List Nat`, so the element type placeholder is solved.

</div>

<div class="term">

**From a function type**Elaborating `(fun x => x) 3` creates constraints between the anonymous lambda's domain, the argument `3`, and the result. Solving those constraints gives the binder type `Nat`.

</div>

<div class="term">

**When solving fails**Some constraints cannot be satisfied. If Lean must make `Nat` and `Bool` definitionally equal, no metavariable assignment can repair the mismatch, so elaboration reports a type error instead of inventing a value.

</div>

</div>

</div>

<div class="section">

## What `MetaM` can see

`MetaM` adds expression-reasoning state above`CoreM`. Its state contains the metavariable context, caches, postponed universe constraints, diagnostics, and bookkeeping for let-declaration unfolding. Its context contains the local context, local instances, definitional-equality context, typeclass-resolution depth, reduction controls, and configuration used by operations such as `inferType`, `whnf`, and`isDefEq`.

    -- Lean/Meta/Basic.lean, selected source
    structure State where
      mctx             : MetavarContext := {}
      cache            : Cache := {}
      zetaDeltaFVarIds : FVarIdSet := {}
      postponed        : PersistentArray PostponedEntry := {}
      diag             : Diagnostics := {}

    structure Context where
      keyedConfig      : ConfigWithKey := default
      trackZetaDelta   : Bool := false
      zetaDeltaSet     : FVarIdSet := {}
      lctx             : LocalContext := {}
      localInstances   : LocalInstances := #[]
      defEqCtx?        : Option DefEqContext := none
      synthPendingDepth : Nat := 0
      canUnfold?       : Option (Config -> ConstantInfo -> CoreM Bool) := none
      inTypeClassResolution : Bool := false
      cacheInferType   : Bool := true

    abbrev MetaM := ReaderT Context $ StateRefT State CoreM

The important difference from `TermElabM` is the level of abstraction. `MetaM` does not know that the user wrote an infix token or a custom term form. It works with expressions, metavariables, local declarations, and constraints.

</div>

<div class="section">

## `CoreM`: shared compiler context

`CoreM` sits underneath many metaprogramming monads. It provides access to the environment, options, message logging, tracing, and other shared compiler context. In these notes, the important point is not the exact transformer stack; it is that higher-level monads can reuse this common context instead of carrying it by hand.

</div>

<div class="section">

## What `CoreM` can see

`CoreM` is the shared compiler layer underneath`MetaM`. Its state contains the environment, name generators, trace state, caches, messages, info trees, and snapshot tasks. Its context contains file information, options, current namespace and open declarations, heartbeat limits, macro-scope information, the current syntax reference, and cancellation state.

    -- Lean/CoreM.lean, selected source
    structure State where
      env             : Environment
      nextMacroScope  : MacroScope := firstFrontendMacroScope + 1
      ngen            : NameGenerator := {}
      auxDeclNGen     : DeclNameGenerator := {}
      traceState      : TraceState := {}
      cache           : Cache := {}
      messages        : MessageLog := {}
      infoState       : Elab.InfoState := {}
      snapshotTasks   : Array (Language.SnapshotTask Language.SnapshotTree) := #[]

    structure Context where
      fileName        : String
      fileMap         : FileMap
      options         : Options := {}
      ref             : Syntax := Syntax.missing
      currNamespace   : Name := Name.anonymous
      openDecls       : List OpenDecl := []
      maxHeartbeats   : Nat := getMaxHeartbeats options
      currMacroScope  : MacroScope := firstFrontendMacroScope
      cancelTk?       : Option IO.CancelToken := none

    abbrev CoreM := ReaderT Context <| StateRefT State (EIO Exception)

This is why many higher-level operations can log messages, find declarations, resolve names relative to namespaces and opens, allocate fresh names, and respect options without manually threading all of that data through every function call.

</div>

<div class="section">

## A definitional equality probe

This command starts at the command layer, elaborates two terms, asks`MetaM` for the type of the left expression, elaborates the right expression against that type, and then asks whether the two expressions are definitionally equal.

    elab "#defeq " lhs:term " =?= " rhs:term : command => do
      liftTermElabM do
        let lhsExpr <- Term.elabTerm lhs none
        let lhsType <- Meta.inferType lhsExpr
        let rhsExpr <- Term.elabTermEnsuringType rhs lhsType
        Term.synthesizeSyntheticMVarsNoPostponing
        if <- Meta.isDefEq lhsExpr rhsExpr then
          logInfo "defeq"
        else
          logInfo "not defeq"

    #defeq (Nat.succ 1) =?= 2
    -- defeq

    #defeq (1 : Nat) =?= 2
    -- not defeq

The example is deliberately small. It shows why the monad map is not a pipeline of isolated boxes: command elaboration, term elaboration, and meta-level equality checking cooperate inside one command.

</div>

<div class="section">

## The service split

<div class="two-column">

<div class="box">

### `MetaM`

Metavariable context, local context, type inference, reduction, unification, definitional equality, typeclass search, and hole assignment.

</div>

<div class="box">

### `CoreM`

Environment, options, messages, tracing, name generation, and cancellation state. This is the shared compiler context.

</div>

</div>

</div>

<div class="section">

## The relationship in one sentence

<div class="box note">

`TermElabM` is where term syntax becomes an expression.`MetaM` answers the type-directed questions needed to make that expression valid. `CoreM` provides the environment and message machinery underneath both.

</div>

</div>

[Previous: Term elaboration: Syntax becomes Expr](07-term-elaboration.md)<a href="09-tactic.md" class="next">Next: TacticM: proof goals as elaboration state</a>

</div>
