namespace Chapter0.NumberGuessing

inductive GuessError where
  | notANumber
  | tooSmall
  | tooLarge
  | outOfFuel
deriving Repr, BEq

def describe : GuessError → String
  | .notANumber => "Not a number."
  | .tooSmall => "Too small."
  | .tooLarge => "Too large."
  | .outOfFuel => "Out of guesses."

inductive Result (err value : Type) where
  | ok (x : value)
  | error (e : err)
deriving Repr, BEq

def Result.bind : Result err a → (a → Result err b) → Result err b
  | .ok x, k => k x
  | .error e, _ => .error e

instance : Monad (Result err) where
  pure := .ok
  bind := .bind

def parseGuess (line : String) : Result GuessError Nat :=
  match line.trimAscii.toNat? with
  | none => .error .notANumber
  | some n => .ok n

def judge (secret guess : Nat) : Result GuessError Unit :=
  match compare guess secret with
  | .lt => .error .tooSmall
  | .gt => .error .tooLarge
  | .eq => .ok ()

def checkLine (secret : Nat) (line : String) : Result GuessError Unit := do
  let guess ← parseGuess line
  judge secret guess

#guard checkLine 42 "42" == .ok ()
#guard checkLine 42 "41" == .error .tooSmall
#guard checkLine 42 "100" == .error .tooLarge
#guard checkLine 42 "forty-two" == .error .notANumber

def play (secret : Nat) : (fuel : Nat) → IO Unit
  | 0 => IO.println (describe .outOfFuel ++ s!" It was {secret}.")
  | fuel + 1 => do
    IO.print "> "
    let line ← (← IO.getStdin).getLine
    match checkLine secret line with
    | .ok () => IO.println "Correct."
    | .error e =>
      IO.println (describe e)
      play secret fuel

def randomGame (guesses : Nat := 7) : IO Unit := do
  IO.println s!"I picked a number between 1 and 100. You have {guesses} guesses."
  let secret ← IO.rand 1 100
  play secret guesses

end Chapter0.NumberGuessing
