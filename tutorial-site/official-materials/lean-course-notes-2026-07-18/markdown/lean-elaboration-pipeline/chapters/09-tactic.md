<div class="content" role="main">

<div class="chapter">

# TacticM: proof goals as elaboration state

</div>

<div class="section">

## From a term to goals

A `by` block appears in a term position, but its body is parsed as tactic syntax. The surrounding term elaborator knows the expected type of the proof. It creates an initial metavariable goal whose target is that expected type, then runs tactic elaboration to solve the goal.

    example : 1 = 1 := by
      rfl

In this example, the initial goal has target `1 = 1`. The tactic `rfl` closes that goal by assigning the metavariable a proof expression.

</div>

<div class="section">

## The monad stack

The extra thing in `TacticM` is not a new expression language. It is a layer of proof-state management above`TermElabM`. A tactic still has access to term elaboration, metavariables, local contexts, messages, and the environment through the monads below it.

    -- Lean/Elab/Tactic/Basic.lean and Lean/Elab/Term/TermElabM.lean
    structure State where
      goals : List MVarId

    structure Context where
      elaborator : Name
      recover    : Bool := true

    abbrev TacticM := ReaderT Context $ StateRefT State TermElabM
    abbrev Tactic  := Syntax -> TacticM Unit

The source shape is revealing: a tactic returns `Unit`. The useful result is the updated goal state. If the goal list becomes empty, the proof term has been constructed.

</div>

<div class="section">

## A tactic macro

Some tactic extensions are only syntax rewrites. They do not inspect or modify goals directly; they expand into other tactic syntax.

    macro "finish_rfl" : tactic => `(tactic| rfl)

    example : 1 = 1 := by
      finish_rfl

Here `finish_rfl` is accepted because it is syntax in the`tactic` category. Macro expansion rewrites it to`rfl`, and then the ordinary tactic elaborator for`rfl` does the proof work.

</div>

<div class="section">

## A tactic elaborator

A tactic elaborator runs in `TacticM`, so it can inspect the current goal state. This one logs the number of current goals and leaves them unchanged.

    elab "count_goals" : tactic => do
      let goals <- getGoals
      logInfo m!"goals: {goals.length}"

    example : True := by
      count_goals
      trivial
    -- goals: 1

The call to `getGoals` reads the tactic state. The next tactic, `trivial`, closes the remaining goal.

</div>

<div class="section">

## How this fits the route to `Expr`

Tactics are not a detour away from expressions. They are another way to construct them. The input is tactic syntax; the working state is a list of metavariable goals; the final product is still a proof expression that Lean can check.

<div class="box note">

This is why `TacticM` sits near `TermElabM`and `MetaM` on the monad map. Tactics rely on term elaboration and meta-level reasoning, but they add goal-state control as their own local capability.

</div>

</div>

[Previous: MetaM and CoreM: services used by the elaborator](08-meta-core.md)<a href="10-wrapping-up.md" class="next">Next: Wrapping up: what lies beyond this path</a>

</div>
