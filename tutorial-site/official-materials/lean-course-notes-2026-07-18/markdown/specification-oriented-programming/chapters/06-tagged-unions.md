<div class="content" role="main">

<div class="chapter">

# Stage 6: Tagged Unions

A variant reads a tag and payload, then selects the matching alternative.

[Download Stage06Variants.lean](../../../sources/specification-oriented-programming/06-tagged-unions.lean)

</div>

<div>

<div class="section">

## Alternatives Beside Object Fields

An object schema holds required fields; a union schema holds tagged alternatives. They join `Schema` in one mutually inductive definition, so the payload of an alternative can itself be any schema.

    mutual
      inductive Schema : Type where
        | null : Schema
        | boolean : Schema
        | string : Schema
        | natural : Schema
        | object : ObjectSchema → Schema
        | variant : UnionSchema → Schema

      inductive ObjectSchema : Type where
        | empty : ObjectSchema
        | field : String → Schema → ObjectSchema → ObjectSchema

      inductive UnionSchema : Type where
        | empty : UnionSchema
        | alternative : String → Schema → UnionSchema → UnionSchema
    end

</div>

<div class="section">

## Interpreting a Choice

    mutual
      def Schema.interpret : Schema → Type
        | .null => Unit
        | .boolean => Bool
        | .string => String
        | .natural => Nat
        | .object fields => fields.interpret
        | .variant alternatives => alternatives.interpret

      def ObjectSchema.interpret : ObjectSchema → Type
        | .empty => Unit
        | .field _ schema rest => schema.interpret × rest.interpret

      def UnionSchema.interpret : UnionSchema → Type
        | .empty => Empty
        | .alternative _ schema rest => schema.interpret ⊕ rest.interpret
    end

`variant` delegates its result type to its alternatives. An empty union has type `Empty`; each alternative contributes its payload type on the left of a sum and leaves the remaining alternatives on the right.

</div>

<div class="section">

## Tag and Payload

A variant is encoded as a JSON object with a `"tag"` field and a `"payload"` field. The compiler extracts those values, then walks the declared alternatives until it finds the matching tag.

    | .variant alternatives => do
      let (tag, payload) ← tagAndPayload
      compileVariant tag payload alternatives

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

A payload is decoded by the selected payload schema. Reaching `empty` means that no tag matched, so an unknown tag fails.

</div>

<div class="section">

## Attendance Choices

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

    def onSiteValue : AttendanceValue :=
      .inr <| .inl (.inl (), (.inr <| .inl (), ()))

    def remoteAttendance : Lean.Json :=
      json% { tag : "remote", payload : "https://example.edu/room" }

    def remoteValue : AttendanceValue :=
      .inl "https://example.edu/room"

The day and meal choices use null payloads, while `onSiteInfo` is a closed object with `arrival` and `meals` fields. At the outer level, `remote` carries a string and `onSite` carries that object. The source abbreviates the nested sum as `AttendanceValue`: `remoteValue` selects its first branch, while `onSiteValue` first moves to the second branch and then selects it.

</div>

</div>

[Previous: Stage 5: closed records](05-records.md)<a href="07-primitive-properties.md" class="next">Next: Stage 7: primitive properties</a>

</div>
