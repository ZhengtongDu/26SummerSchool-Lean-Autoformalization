import Lean.Data.Json.Elab
import LeanJsonVerifier.Stages.Stage05Records
import LeanJsonVerifier.Stages.Stage04Schema

namespace LeanJsonVerifier.Stage06

open LeanJsonVerifier.Stage03

mutual
  /-- A closed description of a JSON shape. -/
  inductive Schema : Type where
    | null : Schema
    | boolean : Schema
    | string : Schema
    | natural : Schema
    | object : ObjectSchema → Schema
    | variant : UnionSchema → Schema

  /-- Required object fields, each paired with the schema for its value. -/
  inductive ObjectSchema : Type where
    | empty : ObjectSchema
    | field : String → Schema → ObjectSchema → ObjectSchema

  /-- Tagged alternatives, each paired with the schema for its payload. -/
  inductive UnionSchema : Type where
    | empty : UnionSchema
    | alternative : String → Schema → UnionSchema → UnionSchema
end

mutual
  /-- The Lean type constructed by successful verification of a schema. -/
  def Schema.interpret : Schema → Type
    | .null => Unit
    | .boolean => Bool
    | .string => String
    | .natural => Nat
    | .object fields => fields.interpret
    | .variant alternatives => alternatives.interpret

  /-- The nested-product type constructed by successful verification of object fields. -/
  def ObjectSchema.interpret : ObjectSchema → Type
    | .empty => Unit
    | .field _ schema rest => schema.interpret × rest.interpret

  /-- The nested-sum type constructed by successful verification of variants. -/
  def UnionSchema.interpret : UnionSchema → Type
    | .empty => Empty
    | .alternative _ schema rest => schema.interpret ⊕ rest.interpret
end

/-- The declared JSON object keys of an object schema. -/
def ObjectSchema.keys : ObjectSchema → List String
  | .empty => []
  | .field key _ rest => key :: rest.keys

mutual
  /-- Decode the JSON value in the current `VerifyM` context according to a schema. -/
  def compile (schema : Schema) : VerifyM schema.interpret := do
    match schema with
    | .null =>
      let json ← read
      match json with
      | .null => pure ()
      | _ => failure
    | .boolean => LeanJsonVerifier.Stage04.liftDecode fun json => json.getBool?
    | .string => LeanJsonVerifier.Stage04.liftDecode fun json => json.getStr?
    | .natural => LeanJsonVerifier.Stage04.liftDecode fun json => json.getNat?
    | .object fields =>
      let json ← read
      match json with
      | .obj object =>
        if objectHasOnly object fields.keys then
          compileFields object fields
        else
          failure
      | _ => failure
    | .variant alternatives => do
      let (tag, payload) ← tagAndPayload
      compileVariant tag payload alternatives

  /-- Decode each required object field in declaration order. -/
  def compileFields (object : Std.TreeMap.Raw String Lean.Json)
      (fields : ObjectSchema) : VerifyM fields.interpret :=
    match fields with
    | .empty => pure ()
    | .field key schema rest => do
      let value ← valueAtKey object key
      let fieldValue ← verify value (compile schema)
      let restValues ← compileFields object rest
      pure (fieldValue, restValues)

  /-- Decode the payload for the alternative selected by a variant tag. -/
  def compileVariant (tag : String) (payload : Lean.Json)
      (alternatives : UnionSchema) : VerifyM alternatives.interpret :=
    match alternatives with
    | .empty => failure
    | .alternative expectedTag schema rest =>
      if tag == expectedTag then do
        let value ← verify payload (compile schema)
        pure (.inl value)
      else do
        let restValue ← compileVariant tag payload rest
        pure (.inr restValue)
end

def arrivalDay : Schema :=
  .variant <| .alternative "friday" .null <|
    .alternative "saturday" .null .empty

def mealChoice : Schema :=
  .variant <| .alternative "standard" .null <|
    .alternative "vegetarian" .null <|
      .alternative "vegan" .null .empty

def onSiteInfo : Schema :=
  .object <| .field "arrival" arrivalDay <| .field "meals" mealChoice .empty

def attendance : Schema :=
  .variant <| .alternative "remote" .string <|
    .alternative "onSite" onSiteInfo .empty

def onSiteAttendance : Lean.Json :=
  json% {
    tag : "onSite",
    payload : {
      arrival : { tag : "friday", payload : null },
      meals : { tag : "vegetarian", payload : null }
    }
  }

abbrev ArrivalDayValue := Unit ⊕ (Unit ⊕ Empty)

abbrev MealChoiceValue := Unit ⊕ (Unit ⊕ (Unit ⊕ Empty))

abbrev OnSiteInfoValue := ArrivalDayValue × (MealChoiceValue × Unit)

abbrev AttendanceValue := String ⊕ (OnSiteInfoValue ⊕ Empty)

def onSiteValue : AttendanceValue :=
  .inr <| .inl (.inl (), (.inr <| .inl (), ()))

def validAttendanceWithValue (json : Lean.Json)
    (expected : AttendanceValue) : Bool :=
  match runVerifyM (compile attendance) json with
  | none => false
  | some value =>
    let actual : AttendanceValue := by
      simp only [attendance, onSiteInfo, arrivalDay, mealChoice,
        Schema.interpret, ObjectSchema.interpret, UnionSchema.interpret] at value
      exact value
    actual == expected

example : validAttendanceWithValue onSiteAttendance onSiteValue = true := by
  native_decide

def remoteAttendance : Lean.Json :=
  json% { tag : "remote", payload : "https://example.edu/room" }

def remoteValue : AttendanceValue :=
  .inl "https://example.edu/room"

example : validAttendanceWithValue remoteAttendance remoteValue = true := by
  native_decide

def unknownAttendance : Lean.Json :=
  json% { tag : "hybrid", payload : null }

example : (runVerifyM (compile attendance) unknownAttendance).isNone = true := by
  native_decide

end LeanJsonVerifier.Stage06
