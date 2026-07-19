import Chapter0.LawfulMonad

open Chapter0.LawfulMonad

#check Monad
#check LawfulMonad
#synth LawfulMonad Option

example (x : Option Nat) : (x >>= pure) = x := by simp

#eval twice? (some 21)
