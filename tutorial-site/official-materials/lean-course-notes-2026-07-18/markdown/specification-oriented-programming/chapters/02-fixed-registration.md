<div class="content" role="main">

<div class="chapter">

# Stage 2: A Fixed Registration Decoder

A successful boundary check constructs a Registration; a failed one returns none.

[Download Stage02FixedRegistration.lean](../../../sources/specification-oriented-programming/02-fixed-registration.lean)

</div>

<div>

<div class="section">

Stage 2 implements a direct decoder for registrations. A JSON object maps string keys to JSON values; each key-value pair is a field. This decoder accepts a closed object with exactly four fields, whose keys are `name`, `email`, `attendance`, and `sessions`, then checks each nested value with explicit pattern matching. Its result is `Option Registration`: `some Registration` contains a trusted domain value, and `none` represents a rejected JSON value. The decoder uses one shared helper for tagged values: a closed object with a `tag` field whose value is a string and a `payload` field.

    {
      "name": "Ada",
      "email": "[email protected]",
      "attendance": {
        "tag": "onSite",
        "payload": {
          "arrival": { "tag": "friday", "payload": null },
          "meals": { "tag": "vegetarian", "payload": null }
        }
      },
      "sessions": [
        { "tag": "foundations", "payload": null }
      ]
    }

</div>

<div class="section">

## One Tagged-Value Shape

    def tagAndPayload? : Lean.Json → Option (String × Lean.Json)
      | .obj object =>
        if objectHasOnly object ["tag", "payload"] then
          match object.get? "tag", object.get? "payload" with
          | some (.str tag), some payload => some (tag, payload)
          | _, _ => none
        else
          none
      | _ => none

Every tagged value goes through this one function. A null payload is not a second JSON shape; it is a special payload case. Arrival days, meal choices, and sessions accept a known tag only when the extracted payload is `null`. Attendance uses the same result, accepting either a nonempty zoom-ID payload for `"remote"` or an `"onSite"` payload with `arrival` and `meals` fields.

</div>

<div class="section">

## Turning a JSON String into a Nonempty String

    def nonemptyString? : Lean.Json → Option NonemptyString
      | .str value =>
        if nonempty : value ≠ "" then
          some { value := value, nonempty := nonempty }
        else
          none
      | _ => none

    class inductive Decidable (p : Prop) where
      | isFalse (h : Not p) : Decidable p
      | isTrue (h : p) : Decidable p

    abbrev DecidableEq (α : Sort u) :=
      (a b : α) → Decidable (Eq a b)

The expression `value == ""` uses `BEq String`, an executable comparison that returns a `Bool`. By contrast, `value = ""` is a proposition. These are separate interfaces: merely having both does not make an arbitrary `==` comparison mean propositional equality.

As the source listing shows, `DecidableEq` returns a `Decidable` result for each equality proposition: a decision paired with a certificate. `isTrue h` says the procedure accepted a proposition `p` and carries `h : p`; `isFalse h` says it rejected `p` and carries a proof that `p` is impossible. It makes `decide (a = b)` produce a Boolean whose result corresponds to `a = b`; `LawfulBEq` is the contract that connects `BEq` to equality.

Lean uses that decision computationally to choose an `if` branch. For `if nonempty : value ≠ "" then`, the successful branch also receives the matching certificate as `nonempty`, the proof needed to construct a `NonemptyString`.

</div>

<div class="section">

## Constructing a Registration

    def verifyRegistration : Lean.Json → Option Registration
      | .obj object =>
        if objectHasOnly object ["name", "email", "attendance", "sessions"] then
          match object.get? "name", object.get? "email",
              object.get? "attendance", object.get? "sessions" with
          | some nameJson, some emailJson, some attendanceJson, some sessionsJson =>
            match nonemptyString? nameJson, nonemptyString? emailJson,
                attendance? attendanceJson, chosenSessions? sessionsJson with
            | some name, some email, some attendance, some sessions =>
              some { name, email, attendance, sessions }
            | _, _, _, _ => none
          | _, _, _, _ => none
        else
          none
      | _ => none

`attendance?` constructs the matching `Attendance` constructor, and `chosenSessions?` decodes each session before establishing that the list is nonempty and contains no duplicates. Only when all four top-level decoders succeed can Lean construct the `Registration` record. Missing or extra fields, unknown tags, empty strings, empty session lists, and duplicate sessions all produce `none`.

The public boundary is `verifyRegistration : Lean.Json → Option Registration`. `verifyText : String → Option Registration` first parses JSON text and then calls that decoder, returning `none` when parsing fails.

</div>

</div>

[Previous: Stage 1: typed registration](01-typed-registration.md)<a href="03-verification-monad.md" class="next">Next: Stage 3: verification monad</a>

</div>
