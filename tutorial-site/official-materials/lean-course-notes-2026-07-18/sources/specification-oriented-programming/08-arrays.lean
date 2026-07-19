import Lean.Data.Json.Elab
import LeanJsonVerifier.Stages.Stage07Properties

namespace LeanJsonVerifier.Stage08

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
    | stringWithProperty (property : String → Bool) : Schema
    | naturalWithProperty (property : Nat → Bool) : Schema
    | array : Schema → Schema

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
    | .stringWithProperty property => { value : String // property value }
    | .naturalWithProperty property => { value : Nat // property value }
    | .array itemSchema => List itemSchema.interpret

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
    | .stringWithProperty property =>
      let value ← LeanJsonVerifier.Stage04.liftDecode fun json => json.getStr?
      if valid : property value then
        pure ⟨value, valid⟩
      else
        failure
    | .naturalWithProperty property =>
      let value ← LeanJsonVerifier.Stage04.liftDecode fun json => json.getNat?
      if valid : property value then
        pure ⟨value, valid⟩
      else
        failure
    | .array itemSchema =>
      let json ← read
      match json with
      | .arr items => items.toList.mapM fun item => verify item (compile itemSchema)
      | _ => failure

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

def nonemptyString (value : String) : Bool :=
  value != ""

def adultAge (value : Nat) : Bool :=
  decide (18 ≤ value)

def refinedAttendee : Schema :=
  .object <| .field "name" (.stringWithProperty nonemptyString) <|
    .field "age" (.naturalWithProperty adultAge) .empty

def refinedAttendees : Schema :=
  .array refinedAttendee

def refinedAttendeesJson : Lean.Json :=
  json% [
    { name : "Ada", age : 37 },
    { name : "Grace", age : 28 }
  ]

abbrev RefinedAttendeeValue :=
  { value : String // nonemptyString value } ×
    ({ value : Nat // adultAge value } × Unit)

def refinedAttendeesValue : List RefinedAttendeeValue :=
  [
    (⟨"Ada", by native_decide⟩, (⟨37, by native_decide⟩, ())),
    (⟨"Grace", by native_decide⟩, (⟨28, by native_decide⟩, ()))
  ]

def validRefinedAttendeesWithValue (json : Lean.Json)
    (expected : List RefinedAttendeeValue) : Bool :=
  match runVerifyM (compile refinedAttendees) json with
  | none => false
  | some value =>
    let actual : List RefinedAttendeeValue := by
      simp only [refinedAttendees, refinedAttendee, Schema.interpret,
        ObjectSchema.interpret] at value
      exact value
    actual.map (fun attendee => (attendee.1.val, attendee.2.1.val)) ==
      expected.map (fun attendee => (attendee.1.val, attendee.2.1.val))

example : validRefinedAttendeesWithValue refinedAttendeesJson refinedAttendeesValue = true := by
  native_decide

def invalidRefinedAttendeesJson : Lean.Json :=
  json% [
    { name : "Ada", age : 37 },
    { name : "", age : 28 }
  ]

example : (runVerifyM (compile refinedAttendees) invalidRefinedAttendeesJson).isNone = true := by
  native_decide

end LeanJsonVerifier.Stage08
