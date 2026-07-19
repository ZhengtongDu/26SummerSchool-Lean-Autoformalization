namespace Chapter0.LawfulMonad

-- The operations and their laws are separate interfaces in Lean.
#check Monad
#check LawfulMonad

#synth Monad Option
#synth LawfulMonad Option

def twice? (x : Option Nat) : Option Nat := do
  let n ← x
  pure (n * 2)

-- The unit laws can be used by simplification once LawfulMonad is available.
example (x : Option Nat) : (x >>= pure) = x := by simp

example (n : Nat) : (pure n >>= fun x : Nat => some (x + 1)) = some (n + 1) := by
  simp

#guard twice? (some 4) == some 8
#guard twice? none == none

end Chapter0.LawfulMonad
