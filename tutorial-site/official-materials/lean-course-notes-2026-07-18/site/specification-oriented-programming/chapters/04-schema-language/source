import LeanJsonVerifier.Stages.Stage03VerifyM

namespace LeanJsonVerifier.Stage04

open LeanJsonVerifier.Stage03

def liftDecode {ε α : Type} (decode : Lean.Json → Except ε α) : VerifyM α := do
  let json ← read
  match decode json with
  | .ok value => pure value
  | .error _ => failure

/-- A JSON shape together with the Lean value constructed when it verifies. -/
inductive Schema : Type → Type where
  | null : Schema Unit
  | boolean : Schema Bool
  | string : Schema String
  | natural : Schema Nat

/-- Decode the JSON value in the current `VerifyM` context according to a schema. -/
def compile {α : Type} (schema : Schema α) : VerifyM α := do
  match schema with
  | .null =>
    let json ← read
    match json with
    | .null => pure ()
    | _ => failure
  | .boolean => liftDecode fun json => json.getBool?
  | .string => liftDecode fun json => json.getStr?
  | .natural => liftDecode fun json => json.getNat?

end LeanJsonVerifier.Stage04
