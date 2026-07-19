<div class="content" role="main">

<div class="chapter">

# Stage 10: Nested Structures and Inductives

Structures become objects; inductives become tagged variants with constructor payloads.

[Download Stage10NestedTypes.lean](../../../sources/specification-oriented-programming/10-nested-types.lean)

</div>

<div>

<div class="section">

## A Recursive Meta Function

`schemaFor` now calls an explicitly `partial` recursive meta function. It follows a named field type: primitive types map to primitive schemas, a nested structure maps to an object, and an inductive type maps to a tagged variant.

    partial def schemaTermForType (ref : Syntax) (type : Expr) :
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
          ...

</div>

<div class="section">

## Objects and Constructor Payloads

    if let some structureInfo := getStructureInfo? env typeName then
      let fieldNames :=
        getStructureFieldsFlattened env typeName (includeSubobjectFields := false)
      ...
      `(term| .object $fieldsTerm)
    else
      let alternatives ← inductiveInfo.ctors.mapM fun constructorName => do
        ...
        let payload ← match constructorFields.toList with
          | [] => `(term| .null)
          | [(_, fieldType)] => schemaTermForType ref fieldType
          | fields =>
            ...
            `(term| .object $fieldsTerm)
        return (constructorName.getString!, payload)
      `(term| .variant $alternativesTerm)

Nested structures become JSON objects. For an inductive constructor, no fields mean a `null` payload, one field uses that field's schema directly, and several named fields become an object payload.

</div>

<div class="section">

## A Nested Registration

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

The `onSite` constructor is the second alternative, so its value begins `.inr (.inl ...)`. Its location payload is the nested product built from the `Location` object fields.

</div>

<div class="section">

## Rejected Boundaries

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

The nested location object is missing its `city` field, so the complete registration is rejected. The generator also rejects parameters, universes, indices, inherited fields, anonymous binders in multi-field constructors, and unsupported types. A recursive named type can make this partial generator keep unfolding until Lean itself fails, for example with a stack overflow.

</div>

</div>

[Previous: Stage 9: meta schema](09-meta-schema.md)<a href="../../specification-oriented-programming.md" class="next">Back to contents</a>

</div>
