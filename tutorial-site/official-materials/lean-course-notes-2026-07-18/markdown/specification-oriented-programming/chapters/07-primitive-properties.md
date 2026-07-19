<div class="content" role="main">

<div class="chapter">

# Stage 7: Primitive Properties

Successful checks construct subtype values that carry evidence of the property.

[Download Stage07Properties.lean](../../../sources/specification-oriented-programming/07-primitive-properties.lean)

</div>

<div>

<div class="section">

## Refining Primitive Shapes

A property belongs to the primitive value it constrains. These two schema constructors store a Boolean predicate and interpret to subtypes, so a successful decoder returns both a value and evidence that it satisfies the predicate.

    -- The new Schema constructors:
    | stringWithProperty (property : String → Bool) : Schema
    | naturalWithProperty (property : Nat → Bool) : Schema

    -- The matching interpretation branches:
    | .stringWithProperty property => { value : String // property value }
    | .naturalWithProperty property => { value : Nat // property value }

</div>

<div class="section">

## Constructing the Refined Value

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

`Stage04.liftDecode` first converts a JSON primitive mismatch into verification failure. After it supplies the decoded value, the `if valid : property value` branch supplies the evidence needed by the subtype constructor `⟨value, valid⟩`. A false predicate also rejects the input.

</div>

<div class="section">

## A Refined Attendee

    def nonemptyString (value : String) : Bool :=
      value != ""

    def adultAge (value : Nat) : Bool :=
      decide (18 ≤ value)

    def refinedAttendee : Schema :=
      .object <| .field "name" (.stringWithProperty nonemptyString) <|
        .field "age" (.naturalWithProperty adultAge) .empty

    def refinedAttendeeJson : Lean.Json :=
      json% { name : "Ada", age : 37 }

    def refinedAttendeeValue :
        { value : String // nonemptyString value } ×
          ({ value : Nat // adultAge value } × Unit) :=
      (⟨"Ada", by native_decide⟩, (⟨37, by native_decide⟩, ()))

    def emptyNameRefinedAttendee : Lean.Json :=
      json% { name : "", age : 37 }

    def underageRefinedAttendee : Lean.Json :=
      json% { name : "Ada", age : 17 }

The accepted attendee constructs the displayed subtype values for `"Ada"` and `37`. An empty name fails `nonemptyString`, and age `17` fails `adultAge`, so both inputs are rejected. These primitive schemas can appear in object fields now and can also be reused as array item schemas.

</div>

<div class="box note">

### Question

If one generic refinement constructor replaced these two primitive-specific constructors, why would its predicate need an argument type that depends on `schema.interpret`?

</div>

</div>

[Previous: Stage 6: tagged unions](06-tagged-unions.md)<a href="08-arrays.md" class="next">Next: Stage 8: arrays</a>

</div>
