namespace Chapter0.ListsAndFold

def factorial : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * factorial n

def factIter (product : Nat) : Nat → Nat
  | 0 => product
  | n + 1 => factIter (product * (n + 1)) n

def foldl (step : b → a → b) (acc : b) : List a → b
  | [] => acc
  | x :: xs => foldl step (step acc x) xs

def len : List a → Nat
  | [] => 0
  | _ :: xs => len xs + 1

def concat : List a → List a → List a
  | [], ys => ys
  | x :: xs, ys => x :: concat xs ys

def rev : List a → List a
  | [] => []
  | x :: xs => concat (rev xs) [x]

def filter (p : a → Bool) : List a → List a
  | [] => []
  | x :: xs => if p x then x :: filter p xs else filter p xs

def lenFold (xs : List a) : Nat :=
  foldl (fun n _ => n + 1) 0 xs

def revFold (xs : List a) : List a :=
  foldl (fun acc x => x :: acc) [] xs

def concatFold (xs ys : List a) : List a :=
  foldl (fun acc x => x :: acc) ys (revFold xs)

def filterFold (p : a → Bool) (xs : List a) : List a :=
  revFold (foldl (fun acc x => if p x then x :: acc else acc) [] xs)

#guard factorial 4 == 24
#guard factIter 1 4 == 24
#guard foldl (fun product n => product * n) 1 [1, 2, 3, 4] == 24
#guard lenFold ["a", "b", "c"] == 3
#guard revFold [1, 2, 3] == [3, 2, 1]
#guard concatFold [1, 2] [3, 4] == [1, 2, 3, 4]
#guard filterFold (fun n => n % 2 == 0) [1, 2, 3, 4, 5, 6] == [2, 4, 6]

end Chapter0.ListsAndFold
