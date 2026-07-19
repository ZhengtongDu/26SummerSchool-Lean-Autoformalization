<div class="content" role="main">

<div class="chapter">

# Stage 4: A Typed Primitive Schema

The schema index records the type of the value produced by successful verification.

[Download Stage04Schema.lean](../../../sources/specification-oriented-programming/04-schema-language.lean)

</div>

<div>

<div class="section">

## Repeated Primitive Checks

Stage 3 improved the control flow of the fixed registration decoder, but it still writes each primitive JSON check by hand. A string decoder reads the current value, checks that it is a JSON string, and returns a Lean `String`. The boolean and natural-number cases follow the same shape, but promise different Lean results. We need a description that puts that promise next to the JSON shape.

Instead of a single untyped schema type, this stage indexes a schema by the type it constructs. The index prevents a schema for JSON strings from being treated as though it produced a `Nat`.

</div>

<div class="section">

## A Schema Carries Its Result Type

    inductive Schema : Type → Type where
      | null    : Schema Unit
      | boolean : Schema Bool
      | string  : Schema String
      | natural : Schema Nat

The constructor after the colon gives the exact result of successful decoding. JSON `null` has no informative Lean payload, so its schema produces `Unit` and the value `()`. The other primitive schemas produce `Bool`, `String`, and `Nat` respectively. This is an algebraic description of a JSON shape and the Lean value that shape can justify.

</div>

<div class="section">

## Compile into the Existing Verification Monad

    def liftDecode {ε α : Type} (decode : Lean.Json → Except ε α) : VerifyM α := do
      let json ← read
      match decode json with
      | .ok value => pure value
      | .error _ => failure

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

The result type of `compile` follows from the schema index: `compile .string` has type `VerifyM String`, while `compile .natural` has type `VerifyM Nat`. `liftDecode` lifts a JSON `Except` decoder into `VerifyM`: it reads the current JSON value, turns an `.ok` result into the constructed value, and turns every `.error` into verification failure. The three primitive branches therefore only choose Lean's JSON decoder; `OptionT` still short-circuits a mismatch. The compiler constructs the value promised by the schema.

<div class="box note">

### Deliberately primitive

This first typed schema is not recursive. Records, local properties, homogeneous arrays, and tagged variants come in later stages. Keeping this stage to primitive shapes makes the new type index and the reuse of `VerifyM` visible before those larger constructions arrive.

</div>

</div>

</div>

[Previous: Stage 3: verification monad](03-verification-monad.md)<a href="05-records.md" class="next">Next: Stage 5: closed records</a>

</div>
