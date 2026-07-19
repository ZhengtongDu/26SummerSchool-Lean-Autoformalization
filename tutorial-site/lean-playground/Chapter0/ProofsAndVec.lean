namespace Chapter0.ProofsAndVec

def zero_add : (n : Nat) → 0 + n = n
  | 0 => rfl
  | n + 1 => congrArg (· + 1) (zero_add n)

def succ_add : (m n : Nat) → (m + 1) + n = (m + n) + 1
  | _, 0 => rfl
  | m, n + 1 => congrArg (· + 1) (succ_add m n)

def add_comm : (m n : Nat) → m + n = n + m
  | m, 0 => (zero_add m).symm
  | m, n + 1 =>
    Eq.trans (congrArg (· + 1) (add_comm m n)) (succ_add n m).symm

def swapPair : Int × Int → Int × Int := by
  intro p
  constructor
  · exact p.2
  · exact p.1

def len : List a → Nat
  | [] => 0
  | _ :: xs => len xs + 1

def concat : List a → List a → List a
  | [], ys => ys
  | x :: xs, ys => x :: concat xs ys

def len_concat : (xs ys : List a) → len xs + len ys = len (concat xs ys)
  | [], ys => zero_add (len ys)
  | _ :: xs, ys =>
    Eq.trans (succ_add (len xs) (len ys))
      (congrArg (· + 1) (len_concat xs ys))

def concat_assoc : (xs ys zs : List a) →
    concat (concat xs ys) zs = concat xs (concat ys zs)
  | [], _, _ => rfl
  | x :: xs, ys, zs => congrArg (x :: ·) (concat_assoc xs ys zs)

inductive Vec (a : Type) : Nat → Type where
  | nil : Vec a 0
  | cons : a → Vec a n → Vec a (n + 1)

def Vec.append : Vec a m → Vec a n → Vec a (n + m)
  | .nil, ys => ys
  | .cons x xs, ys => .cons x (append xs ys)

#guard swapPair (1, -2) == (-2, 1)

example :
    Vec.append (.cons 1 .nil) (.cons 2 (.cons 3 .nil))
      = .cons 1 (.cons 2 (.cons 3 .nil)) := rfl

end Chapter0.ProofsAndVec
