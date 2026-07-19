import Lean

namespace TutorialModules

namespace Basics
def double (n : Nat) : Nat := n + n
def same {α : Type} (x : α) : α := x
example (P : Prop) : P → P := by
  intro h
  exact h
example (a b c : Nat) (h : a = b) : a + c = b + c := by
  rw [h]
end Basics

namespace Data
inductive Expr where
  | lit : Nat → Expr
  | add : Expr → Expr → Expr
  | mul : Expr → Expr → Expr
deriving Repr, DecidableEq
def size : Expr → Nat
  | .lit _ => 1
  | .add x y => size x + size y + 1
  | .mul x y => size x + size y + 1
def eval : Expr → Nat
  | .lit n => n
  | .add x y => eval x + eval y
  | .mul x y => eval x * eval y
inductive Vec (α : Type) : Nat → Type where
  | nil : Vec α 0
  | cons : α → Vec α n → Vec α (n + 1)
def Vec.append : Vec α m → Vec α n → Vec α (n + m)
  | .nil, ys => ys
  | .cons x xs, ys => .cons x (append xs ys)
class HasNorm (α : Type) where
  norm : α → Nat
def normOf {α : Type} [HasNorm α] (x : α) : Nat := HasNorm.norm x
instance : HasNorm Nat where
  norm n := n
end Data

namespace Effects
def ratio (s t : String) : Option Nat := do
  let m ← s.toNat?
  let n ← t.toNat?
  if n == 0 then none else some (m / n)
end Effects
namespace TutorialModules.Meta

open Lean Elab Tactic Command Meta

#check Syntax
#check Expr
#check mkApp
#check MetaM
#check CoreM
#check TacticM
#check Lean.Elab.Command.CommandElabM
#check Lean.Elab.Term.TermElabM

elab "tutorial_show_syntax" : command => do
  let stx ← `(1 + 2)
  logInfo m!"syntax: {stx}"

tutorial_show_syntax

example : True := by
  run_tac
    let env ← getEnv
    logInfo m!"environment constants: {env.constants.toList.length}"
  trivial

end TutorialModules.Meta

namespace TutorialModules.Diagnostics

set_option pp.all true in
#check @List.length

example (x : Nat) : x + 0 = x := by
  simp

end TutorialModules.Diagnostics
end TutorialModules
