<div class="content" role="main">

<div class="chapter">

# Stage 5: Closed Required Records

A field declaration selects an object key; successful decoding constructs right-nested pairs.

[Download Stage05Records.lean](../../../sources/specification-oriented-programming/05-records.lean)

</div>

<div>

<div class="section">

## Data-first Record Shapes

`Schema` is closed syntax for JSON shapes. Its primitive nodes describe nulls, booleans, strings, and natural numbers. The `object` node points to an `ObjectSchema`: an inductive sequence of required JSON object fields.

</div>

<div class="section">

## Mutually Inductive Object Schemas

    mutual
      inductive Schema : Type where
        | null : Schema
        | boolean : Schema
        | string : Schema
        | natural : Schema
        | object : ObjectSchema → Schema

      inductive ObjectSchema : Type where
        | empty : ObjectSchema
        | field : String → Schema → ObjectSchema → ObjectSchema
    end

    mutual
      def Schema.interpret : Schema → Type
        | .null => Unit
        | .boolean => Bool
        | .string => String
        | .natural => Nat
        | .object fields => fields.interpret

      def ObjectSchema.interpret : ObjectSchema → Type
        | .empty => Unit
        | .field _ schema rest => schema.interpret × rest.interpret
    end

    def personInfo : Schema :=
      .object <| .field "name" .string <| .field "age" .natural .empty

`empty` ends the required-field sequence. Each `field` stores a JSON object key, the schema for that field's value, and the remaining declarations. The two interpretation functions follow this structure directly, so `personInfo` constructs `String × (Nat × Unit)`. This structural recursion needs no `List.foldl` helper or separate termination argument.

</div>

<div class="section">

## Compile Required Fields

    def ObjectSchema.keys : ObjectSchema → List String
      | .empty => []
      | .field key _ rest => key :: rest.keys

    mutual
      def compile (schema : Schema) : VerifyM schema.interpret := do
        let json ← read
        match schema with
        | .object fields =>
          match json with
          | .obj object =>
            if objectHasOnly object fields.keys then
              compileFields object fields
            else
              failure
          | _ => failure
        | ... => ...

      def compileFields (object : Std.TreeMap.Raw String Lean.Json)
          (fields : ObjectSchema) : VerifyM fields.interpret :=
        match fields with
        | .empty => pure ()
        | .field key schema rest => do
          let value ← valueAtKey object key
          let fieldValue ← verify value (compile schema)
          let restValues ← compileFields object rest
          pure (fieldValue, restValues)
    end

`compile` accepts an object only when it has exactly the declared keys. `compileFields` looks up each required field; `valueAtKey` fails if its key is missing. It verifies each value using that field's schema and recurses through the declarations, so the nested pairs preserve declaration order.

</div>

<div class="section">

## A Nested Registration

    def address : Schema :=
      .object <| .field "street" .string <| .field "city" .string <|
        .field "postalCode" .natural .empty

    def registration : Schema :=
      .object <| .field "name" .string <| .field "email" .string <|
        .field "confirmed" .boolean <| .field "address" address .empty

    def registrationJson : Lean.Json :=
      json% {
        name : "Ada Lovelace",
        email : "[email protected]",
        confirmed : true,
        address : {
          street : "12 St. James's Square",
          city : "London",
          postalCode : 10001
        }
      }

    def registrationValue :
        String × (String × (Bool × ((String × (String × (Nat × Unit))) × Unit))) :=
      ("Ada Lovelace", ("[email protected]", (true,
        (("12 St. James's Square", ("London", (10001, ()))), ()))))

The `address` schema is the value schema for the `address` field, so its right-nested product becomes one nested product component within `registration`. The direct JSON value is checked against the complete expected Lean product, including that nested address component.

</div>

</div>

[Previous: Stage 4: typed schema](04-schema-language.md)<a href="06-tagged-unions.md" class="next">Next: Stage 6: tagged unions</a>

</div>
