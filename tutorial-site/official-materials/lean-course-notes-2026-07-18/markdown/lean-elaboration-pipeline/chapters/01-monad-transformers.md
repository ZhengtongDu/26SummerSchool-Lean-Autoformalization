<div class="content" role="main">

<div class="chapter">

# Preliminary: monad transformers

</div>

<div class="section">

## Composable effects

Compiler code rarely needs just one kind of effect. A single step may read options, report messages, inspect an environment, allocate fresh names, and still need one more local capability such as failure or state. Starting over with a plain `Option` or a plain state monad would throw away the surrounding context. A transformer is the mechanism that says: keep the current stack, and add this one extra capability to it.

</div>

<div class="section">

## The basic pattern

A monad transformer takes an existing monad `m` and adds one more feature to it. This is the idea behind much of Lean's compiler infrastructure: a compiler monad is rarely just "IO" or just "state". It is a stack of capabilities: environment lookup, mutable state, messages, exceptions, and effects.

<div class="box note">

### Rule of thumb

If `T` is a transformer, then `T m` means: keep all the effects of `m`, and add the feature that`T` represents.

</div>

</div>

<div class="section">

## `OptionT`: optional failure over another monad

`OptionT m α` is the transformer version of`Option α`. Instead of producing an optional value directly, it runs inside another monad `m`.

<div class="box">

<div class="term">

**Shape**`OptionT m α` behaves like `m (Option α)`.

</div>

<div class="term">

**`some a`**The computation succeeds and returns `a`.

</div>

<div class="term">

**`none`**The computation stops with failure, while still living inside `m`.

</div>

</div>

    -- Schematic shape:
    OptionT IO Nat
    -- means: an IO computation that may or may not produce a Nat
    -- shape: IO (Option Nat)

</div>

<div class="section">

## Implementation of `OptionT`

`OptionT` can be implemented by putting the`Option` result inside the surrounding monad.

    -- Actual definitional shape:
    OptionT m α = m (Option α)

    -- For example:
    OptionT IO Nat = IO (Option Nat)

The following minimal version uses the fresh name`MyOptionT` so it can be pasted into a Lean file without clashing with Lean's existing `OptionT`. To return a value, run the underlying monad and put `some` inside it. To sequence computations, first run the underlying monad, then inspect the `Option` it produced. The helper`MyOptionT.mk` is a no-op conversion from`m (Option α)` to `MyOptionT m α`; it makes the intended layer explicit.

    universe u v

    abbrev MyOptionT (m : Type u -> Type v) (α : Type u) : Type v :=
      m (Option α)

    namespace MyOptionT

    def mk {m : Type u -> Type v} {α : Type u}
        (x : m (Option α)) : MyOptionT m α :=
      x

    def pure {m : Type u -> Type v} [Pure m] {α : Type u} (a : α) :
        MyOptionT m α :=
      MyOptionT.mk (Pure.pure (some a))

    def bind {m : Type u -> Type v} [Monad m] {α β : Type u}
        (x : MyOptionT m α) (k : α -> MyOptionT m β) :
        MyOptionT m β :=
      MyOptionT.mk do
        match <- x with
        | none => Pure.pure none
        | some a => k a

    def fail {m : Type u -> Type v} [Pure m] {α : Type u} : MyOptionT m α :=
      MyOptionT.mk (Pure.pure none)

    def fromOption {m : Type u -> Type v} [Pure m] {α : Type u}
        (x : Option α) : MyOptionT m α :=
      MyOptionT.mk (Pure.pure x)

    instance instMonad {m : Type u -> Type v} [Monad m] :
        Monad (MyOptionT m) where
      pure := MyOptionT.pure
      bind := MyOptionT.bind

    end MyOptionT

<div class="box note">

The outer bind is the bind of `m`. The new behavior is the case split on `Option`: `none` stops the computation, while `some a` passes `a` to the next step. The `Monad` instance tells Lean to use these definitions when a later `MyOptionT` computation is written with `do` notation.

</div>

</div>

<div class="section">

## Using `MyOptionT`

Here the base monad is concrete: `StateM Env`, where the state is a small key-value environment. `StateM` supplies environment access through `get`; `MyOptionT`adds the possibility that a missing key, failed parse, or invalid range stops the computation with `none`.

    abbrev Env := List (String × String)
    abbrev EnvM (α : Type) : Type := StateM Env α

    def lookupNat (key : String) : MyOptionT EnvM Nat :=
      MyOptionT.mk do
        let env <- get
        Pure.pure (env.lookup key >>= String.toNat?)

    def loadRange : MyOptionT EnvM (Nat × Nat) := do
      let lo <- lookupNat "lower"
      let hi <- lookupNat "upper"
      if lo <= hi then
        pure (lo, hi)
      else
        MyOptionT.fail

    #eval loadRange [("lower", "8000"), ("upper", "8080")]
    -- (some (8000, 8080), [("lower", "8000"), ("upper", "8080")])

    #eval loadRange [("lower", "8000")]
    -- (none, [("lower", "8000")])

    #eval loadRange [("lower", "9000"), ("upper", "8000")]
    -- (none, [("lower", "9000"), ("upper", "8000")])

<div class="box note">

`StateM` explains where lookup happens, while `MyOptionT`explains why later lines are skipped after the first`none`.

</div>

</div>

<div class="section">

## `StateT`: state over another monad

`StateT σ m α` is the transformer version of a state computation. It receives a state of type `σ`, returns a value of type `α`, and also returns the next state. The whole transition happens inside the base monad `m`.

<div class="box">

<div class="term">

**Shape**`StateT σ m α` behaves like`σ -> m (α × σ)`.

</div>

<div class="term">

**`get`**Read the current state.

</div>

<div class="term">

**`set`**Replace the state for the rest of the computation.

</div>

</div>

    -- Schematic shape:
    StateT Nat IO String
    -- means: a stateful IO computation
    -- input state: Nat
    -- output value: String
    -- output state: Nat

</div>

<div class="section">

## Implementation of `StateT`

`StateT` is implemented as a function from an incoming state to a computation in the surrounding monad. That computation returns both the ordinary value and the next state.

    -- Actual definitional shape:
    StateT σ m α = σ -> m (α × σ)

    -- For example:
    StateT Nat IO String = Nat -> IO (String × Nat)

This minimal version uses the fresh name `MyStateT` for the same reason. The monad operations are state threading. Returning a value keeps the current state unchanged. Binding runs the first stateful computation, receives both its value and updated state, and gives both to the next computation.

    universe u v

    abbrev MyStateT (σ : Type u) (m : Type u -> Type v) (α : Type u) :
        Type (max u v) :=
      σ -> m (α × σ)

    namespace MyStateT

    def pure {σ : Type u} {m : Type u -> Type v} [Pure m] {α : Type u}
        (a : α) : MyStateT σ m α :=
      fun s => Pure.pure (a, s)

    def bind {σ : Type u} {m : Type u -> Type v} [Monad m] {α β : Type u}
        (x : MyStateT σ m α) (k : α -> MyStateT σ m β) :
        MyStateT σ m β :=
      fun s => do
        let (a, sNext) <- x s
        k a sNext

    end MyStateT

<div class="box note">

The state is not stored globally. It is passed in and returned explicitly, while `m` still provides the surrounding effects such as IO, exceptions, or environment access.

</div>

</div>

<div class="section">

## Why stacking order matters

Transformers are not just labels; their order changes what happens when effects interact. Compare these two shapes:

<div class="two-column">

<div class="box">

### `StateT σ (OptionT m) α`

The state transition itself may fail. If it fails, there is no final `α × σ` result to inspect.

</div>

<div class="box">

### `OptionT (StateT σ m) α`

The state computation always runs and returns a new state, but the value inside that stateful computation may be`none`.

</div>

</div>

<div class="box checkpoint">

This is enough background for the monad map: when we later say`TermElabM` has access to local context, metavariables, messages, options, and environment lookup, read that as a composed set of capabilities rather than one primitive effect.

</div>

</div>

[Contents](../../lean-elaboration-pipeline.md)<a href="02-core-objects.md" class="next">Next: Important objects: Syntax, terms, environments, and Expr</a>

</div>
