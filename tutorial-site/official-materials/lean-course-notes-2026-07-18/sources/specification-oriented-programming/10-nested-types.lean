import Lean.Data.Json.Elab
import Lean.Elab.Command
import Lean.Elab.Deriving.FromToJson
import Lean.Elab.Term
import LeanJsonVerifier.Stages.Stage08Arrays

namespace LeanJsonVerifier.Stage10

open Lean Elab Command Meta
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

syntax "schemaFor " ident " as " ident : command

def objectFieldsTerm : List (String × TSyntax `term) → CommandElabM (TSyntax `term)
  | [] => `(term| .empty)
  | (key, schema) :: rest => do
    let restTerm ← objectFieldsTerm rest
    let keyTerm := Syntax.mkStrLit key
    `(term| .field $keyTerm $schema $restTerm)

def unionAlternativesTerm : List (String × TSyntax `term) → CommandElabM (TSyntax `term)
  | [] => `(term| .empty)
  | (tag, payload) :: rest => do
    let restTerm ← unionAlternativesTerm rest
    let tagTerm := Syntax.mkStrLit tag
    `(term| .alternative $tagTerm $payload $restTerm)

def projectionResultType (structureStx : Syntax) (structureName fieldName : Name) :
    CommandElabM Expr := do
  let env ← getEnv
  let some fieldInfo := getFieldInfo? env structureName fieldName
    | throwErrorAt structureStx "could not inspect field `{fieldName}`"
  liftTermElabM do
    let projection ← getConstInfo fieldInfo.projFn
    forallTelescope projection.type fun _ body => pure body

def validateTypeDeclaration (ref : Syntax) (typeName : Name) : CommandElabM InductiveVal := do
  let .inductInfo inductiveInfo ← getConstInfo typeName
    | throwErrorAt ref "`{typeName}` is not an inductive type or structure"
  unless inductiveInfo.levelParams.isEmpty do
    throwErrorAt ref "universe-polymorphic types are not supported: `{typeName}`"
  unless inductiveInfo.numParams == 0 && inductiveInfo.numIndices == 0 do
    throwErrorAt ref "type parameters and indices are not supported: `{typeName}`"
  return inductiveInfo

/-- Recursively build a closed schema term, rejecting cycles through `visited`. -/
partial def schemaTermForType (ref : Syntax) (type : Expr) (visited : NameSet) :
    CommandElabM (TSyntax `term) := do
  match type with
  | .const typeName _ =>
    if typeName == ``String then
      `(term| .string)
    else if typeName == ``Nat then
      `(term| .natural)
    else if typeName == ``Bool then
      `(term| .boolean)
    else
      if visited.contains typeName then
        throwErrorAt ref "recursive types are not supported: `{typeName}`"
      let inductiveInfo ← validateTypeDeclaration ref typeName
      let visited := visited.insert typeName
      let env ← getEnv
      if let some structureInfo := getStructureInfo? env typeName then
        if structureInfo.fieldInfo.any (fun fieldInfo => fieldInfo.subobject?.isSome) then
          throwErrorAt ref "inherited or subobject fields are not supported: `{typeName}`"
        let fieldNames :=
          getStructureFieldsFlattened env typeName (includeSubobjectFields := false)
        let fields ← fieldNames.toList.mapM fun fieldName => do
          let fieldType ← projectionResultType ref typeName fieldName
          let fieldSchema ← schemaTermForType ref fieldType visited
          return (fieldName.getString!, fieldSchema)
        let fieldsTerm ← objectFieldsTerm fields
        `(term| .object $fieldsTerm)
      else
        let alternatives ← inductiveInfo.ctors.mapM fun constructorName => do
          let constructorInfo ← getConstInfoCtor constructorName
          let constructorFields ← liftTermElabM do
            forallTelescopeReducing constructorInfo.type fun arguments _ => do
              let mut fields := #[]
              for index in *...constructorInfo.numFields do
                let argument := arguments[constructorInfo.numParams + index]!
                let localDeclaration ← argument.fvarId!.getDecl
                fields := fields.push (localDeclaration.userName, localDeclaration.type)
              return fields
          let payload ← match constructorFields.toList with
            | [] => `(term| .null)
            | [(_, fieldType)] => schemaTermForType ref fieldType visited
            | fields =>
              if fields.any (fun (binderName, _) => binderName.isAnonymous) then
                throwErrorAt ref
                  "multi-field constructor `{constructorName}` has an anonymous binder"
              let fields ← fields.mapM fun (binderName, fieldType) => do
                let fieldSchema ← schemaTermForType ref fieldType visited
                return (binderName.getString!, fieldSchema)
              let fieldsTerm ← objectFieldsTerm fields
              `(term| .object $fieldsTerm)
          return (constructorName.getString!, payload)
        let alternativesTerm ← unionAlternativesTerm alternatives
        `(term| .variant $alternativesTerm)
  | _ =>
    throwErrorAt ref "unsupported field type; expected String, Nat, Bool, or a named non-parameterized type"

elab "schemaFor " structureStx:ident " as " generatedName:ident : command => do
  let structureName ← resolveGlobalConstNoOverload structureStx
  let env ← getEnv
  let some _ := getStructureInfo? env structureName
    | throwErrorAt structureStx "`{structureName}` is not a structure"
  let structureType := Expr.const structureName []
  let schemaTerm ← schemaTermForType structureStx structureType {}
  elabCommand (← `(command| def $generatedName : Schema := $schemaTerm))

structure Location where
  street : String
  city : String

inductive Attendance where
  | remote
  | onSite (location : Location)

structure NestedRegistration where
  name : String
  attendance : Attendance
  confirmed : Bool

schemaFor NestedRegistration as nestedRegistrationSchema

def nestedRegistrationJson : Lean.Json :=
  json% {
    name : "Ada",
    attendance : {
      tag : "onSite",
      payload : { street : "12 St. James's Square", city : "London" }
    },
    confirmed : true
  }

abbrev LocationValue := String × (String × Unit)

abbrev AttendanceValue := Unit ⊕ (LocationValue ⊕ Empty)

def nestedRegistrationValue : String × (AttendanceValue × (Bool × Unit)) :=
  ("Ada", (.inr <| .inl ("12 St. James's Square", ("London", ())), (true, ())))

def validNestedRegistrationWithValue (json : Lean.Json)
    (expected : String × (AttendanceValue × (Bool × Unit))) : Bool :=
  match runVerifyM (compile nestedRegistrationSchema) json with
  | none => false
  | some value =>
    let actual : String × (AttendanceValue × (Bool × Unit)) := by
      simp only [nestedRegistrationSchema, Schema.interpret, ObjectSchema.interpret,
        UnionSchema.interpret] at value
      exact value
    actual == expected

example : validNestedRegistrationWithValue nestedRegistrationJson nestedRegistrationValue = true := by
  native_decide

def malformedNestedRegistration : Lean.Json :=
  json% {
    name : "Ada",
    attendance : {
      tag : "onSite",
      payload : { street : "12 St. James's Square" }
    },
    confirmed : true
  }

example : (runVerifyM (compile nestedRegistrationSchema) malformedNestedRegistration).isNone = true := by
  native_decide

end LeanJsonVerifier.Stage10
