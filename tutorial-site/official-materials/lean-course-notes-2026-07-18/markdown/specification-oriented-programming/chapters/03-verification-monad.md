<div class="content" role="main">

<div class="chapter">

# Stage 3: A Verification Monad

The decoder still constructs Registration; its JSON input becomes an implicit context.

[Download Stage03VerifyM.lean](../../../sources/specification-oriented-programming/03-verification-monad.lean)

</div>

<div>

<div class="section">

## Where Stage 2 Starts to Repeat Itself

Stage 2 decodes the registration directly, and that is the right first implementation. Its cost becomes visible as soon as one decoder calls another: a nested JSON value must be passed explicitly, every successful `Option` result needs another `match`, and every unsuccessful branch manually returns `none`.

    def attendance? (json : Lean.Json) : Option Attendance :=
      match tagAndPayload? json with
      | some ("remote", zoomId) =>
        match nonemptyString? zoomId with
        | some zoomId => some (.remote zoomId)
        | none => none
      | some ("onSite", payload) =>
        match onSitePayload? payload with
        | some (arrival, meals) => some (.onSite arrival meals)
        | none => none
      | _ => none

Here `zoomId` and `payload` are JSON values passed to the next decoder by hand. The larger registration decoder repeats the same pattern while looking up the values for several object keys. This is not a problem with the registration rules. It is repeated plumbing for two effects that all of these decoders share: reading a current JSON value and stopping when a check fails.

</div>

<div class="section">

## Make the Effects Explicit

    abbrev VerifyM (α : Type) :=
      OptionT (ReaderM Lean.Json) α

    def runVerifyM {α : Type}
        (spec : VerifyM α) (json : Lean.Json) : Option α :=
      spec.run json

`ReaderM Lean.Json` supplies the current JSON value as context. A decoder can obtain it with `read` instead of receiving another explicit argument. `OptionT` adds the other effect: a rejected JSON value becomes `none`, and the rest of a computation is skipped. Together they turn the two repeated Stage 2 conventions into the ordinary behaviour of `do` notation. Running a verifier still has the boundary type `Lean.Json → Option α`.

</div>

<div class="section">

## Carry Context and Lookup Failure

    def verify {α : Type} (json : Lean.Json)
        (spec : VerifyM α) : VerifyM α :=
      withReader (fun _ => json) spec

    def valueAtKey (object : Std.TreeMap.Raw String Lean.Json)
        (key : String) : VerifyM Lean.Json :=
      OptionT.mk <| pure (object.get? key)

    def tagAndPayload : VerifyM (String × Lean.Json) := do
      let json ← read
      match json with
      | .obj object =>
        if objectHasOnly object ["tag", "payload"] then
          let tagJson ← valueAtKey object "tag"
          let payload ← valueAtKey object "payload"
          match tagJson with
          | .str tag => pure (tag, payload)
          | _ => failure
        else
          failure
      | _ => failure

`verify` runs a nested verifier with another JSON value as its reader context. `valueAtKey` turns an object-key lookup into a `VerifyM` computation: `some value` continues, while `none` becomes failure in the `OptionT` layer. `tagAndPayload` reads the current value and accepts an object only when it has exactly two fields: one whose key is `"tag"` and one whose key is `"payload"`. A non-string tag value, an extra field, or a non-object also selects `failure`.

</div>

<div class="section">

## Sequencing with `do`

    def registration : VerifyM Registration := do
      let json ← read
      match json with
      | .obj object =>
        if objectHasOnly object ["name", "email", "attendance", "sessions"] then
          let nameJson ← valueAtKey object "name"
          let emailJson ← valueAtKey object "email"
          let attendanceJson ← valueAtKey object "attendance"
          let sessionsJson ← valueAtKey object "sessions"
          let name ← verify nameJson nonemptyString
          let email ← verify emailJson nonemptyString
          let attendance ← verify attendanceJson attendance
          let sessions ← verify sessionsJson chosenSessions
          pure { name, email, attendance, sessions }
        else
          failure
      | _ => failure

The `do` notation now exposes the happy path without hiding the checks. Every `←` continues only with a successful result. If an object has a field with an undeclared key, a required key is absent, or one nested decoder rejects its input, the rest of this computation is skipped and the result is `none`. The final `pure` constructs the trusted registration only after every check has succeeded.

<div class="box note">

### Still one fixed shape

This stage intentionally introduces no generic `Schema`. The functions still describe registrations directly. The verification monad removes repeated JSON plumbing first; the next stage can then separate a reusable JSON description from its interpreter.

</div>

</div>

</div>

[Previous: Stage 2: fixed decoder](02-fixed-registration.md)<a href="04-schema-language.md" class="next">Next: Stage 4: typed schema</a>

</div>
