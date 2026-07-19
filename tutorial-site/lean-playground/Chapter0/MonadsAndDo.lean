namespace Chapter0.MonadsAndDo

def div? (m n : Nat) : Option Nat :=
  if n == 0 then none else some (m / n)

def ratioBind (s t : String) : Option Nat :=
  s.toNat?.bind fun m =>
    t.toNat?.bind fun n =>
      div? m n

def ratioInfix (s t : String) : Option Nat :=
  s.toNat? >>= fun m =>
    t.toNat? >>= fun n =>
      div? m n

def ratioDo (s t : String) : Option Nat := do
  let m ← s.toNat?
  let n ← t.toNat?
  div? m n

#guard ratioDo "10" "4" == some 2
#guard ratioDo "10" "0" == none
#guard ratioDo "1o" "4" == none

example : ratioBind = ratioInfix := rfl
example : ratioInfix = ratioDo := rfl

def hop (xs : List Nat) (i : Nat) : Option Nat :=
  xs[i]?

def chaseBind (xs : List Nat) (start : Nat) : Option Nat :=
  (hop xs start).bind fun a =>
    (hop xs a).bind fun b =>
      (hop xs b).bind fun c =>
        (hop xs c).bind fun d =>
          hop xs d

def chaseDo (xs : List Nat) (start : Nat) : Option Nat := do
  let a ← hop xs start
  let b ← hop xs a
  let c ← hop xs b
  let d ← hop xs c
  hop xs d

example : chaseBind = chaseDo := rfl

#guard chaseDo [1, 2, 3, 4, 5, 0] 0 == some 5
#guard chaseDo [9] 0 == none

end Chapter0.MonadsAndDo
