import Chapter0.StateAndIdentity

open Chapter0.StateAndIdentity

def main : IO Unit := do
  let result := runState 0 (do
    let x ← fresh
    let y ← fresh
    pure (x, y))
  IO.println s!"runState = {result}"
  IO.println s!"identity = {runIdentity (do
    let x ← pure 2
    pure (x * 10 + 1))}"
