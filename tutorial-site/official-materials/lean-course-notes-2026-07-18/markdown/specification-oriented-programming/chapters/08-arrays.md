<div class="content" role="main">

<div class="chapter">

# Stage 8: Homogeneous Arrays

The array compiler recursively verifies every item with the same item schema.

[Download Stage08Arrays.lean](../../../sources/specification-oriented-programming/08-arrays.lean)

</div>

<div>

<div class="section">

## One Schema for Every Item

An array schema contains the schema for each of its items. Its interpretation is a Lean list, and its compiler delegates every JSON item to the same recursive verifier.

    -- The new Schema constructor:
    | array : Schema → Schema

    -- The matching interpretation branch:
    | .array itemSchema => List itemSchema.interpret

    -- The matching compile branch:
    | .array itemSchema =>
      let json ← read
      match json with
      | .arr items => items.toList.mapM fun item => verify item (compile itemSchema)
      | _ => failure

</div>

<div class="section">

## Refined Attendees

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

The expected result is a complete list of the subtype-containing values built for each attendee. The array layer does not discard the evidence already constructed by the refined string and natural-number schemas.

</div>

<div class="section">

## Failure Propagates Through the Array

    def invalidRefinedAttendeesJson : Lean.Json :=
      json% [
        { name : "Ada", age : 37 },
        { name : "", age : 28 }
      ]

    example : (runVerifyM (compile refinedAttendees) invalidRefinedAttendeesJson).isNone = true := by
      native_decide

The second item fails the nonempty-name predicate. Because `mapM` propagates that failure, decoding the complete JSON array fails rather than returning a partial list.

</div>

</div>

[Previous: Stage 7: primitive properties](07-primitive-properties.md)<a href="09-meta-schema.md" class="next">Next: Stage 9: meta schema</a>

</div>
