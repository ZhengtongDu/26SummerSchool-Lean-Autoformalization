namespace Chapter0.Comprehension

def listPure (x : a) : List a := [x]

def listBind : List a → (a → List b) → List b
  | [], _ => []
  | x :: xs, k => k x ++ listBind xs k

def products (xs ys : List Nat) : List Nat :=
  listBind xs fun x =>
    listBind ys fun y =>
      listPure (x * y)

def guardedPairs (xs ys : List Int) : List (Int × Int) :=
  listBind xs fun x =>
    listBind ys fun y =>
      if x == y then listPure (x, y) else []

def truthTable : List (Bool × Bool × Bool × Bool) :=
  listBind [false, true] fun p =>
    listBind [false, true] fun q =>
      listBind [false, true] fun r =>
        listPure (p, q, r, !(p && q) || r)

#guard products [1, 2] [10, 20] == [10, 20, 20, 40]
#guard guardedPairs [-2, -1, 0, 1, 2] [-2, -1, 0, 1, 2]
  == [(-2, -2), (-1, -1), (0, 0), (1, 1), (2, 2)]
#guard truthTable.length == 8

end Chapter0.Comprehension
