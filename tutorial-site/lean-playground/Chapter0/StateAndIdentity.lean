namespace Chapter0.StateAndIdentity

inductive State (s : Type) : Type → Type 1 where
  | get : State s s
  | put : s → State s Unit
  | pure : a → State s a
  | bind : State s a → (a → State s b) → State s b

instance : Monad (State s) where
  pure := .pure
  bind := .bind

def runState (init : s) : State s a → a × s
  | .get => (init, init)
  | .put st => ((), st)
  | .pure x => (x, init)
  | .bind xs k =>
    let (x, st) := runState init xs
    runState st (k x)

def fresh : State Nat Nat := do
  let n ← State.get
  State.put (n + 1)
  pure n

#guard runState 0 (do
    let x ← fresh
    let y ← fresh
    pure (x, y))
  == ((0, 1), 2)

example (init : s) (x : a) (k : a → State s b) :
    runState init (State.bind (State.pure x) k) = runState init (k x) := rfl

def Identity (a : Type) : Type := a

instance : Monad Identity where
  pure x := x
  bind x k := k x

def runIdentity (x : Identity a) : a := x

#guard runIdentity (do
    let x ← pure 2
    let y ← pure (x * 10)
    pure (y + 1))
  == 21

end Chapter0.StateAndIdentity
