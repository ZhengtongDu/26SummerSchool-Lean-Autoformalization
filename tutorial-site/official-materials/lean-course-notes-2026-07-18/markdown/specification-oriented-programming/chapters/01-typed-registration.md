<div class="content" role="main">

<div class="chapter">

# Stage 1: The Typed Registration Domain

Start with the values the application wants to trust, rather than with a general schema language.

[Download Stage01Domain.lean](../../../sources/specification-oriented-programming/01-typed-registration.lean)

</div>

<div>

<div class="section">

Our running example is registration for a Lean summer school. Before reading external JSON, it is tempting to store every field in one loose record. That representation is easy to write, but it gives no useful guarantee about the values it holds.

    structure BadRegistration where
      name : String
      email : String
      remote : Bool
      zoomId : String
      arrival : String
      meals : String
      sessions : List String

    def invalid : BadRegistration := {
      name := ""
      email := ""
      remote := true
      zoomId := ""
      arrival := "friday"
      meals := "vegan"
      sessions := []
    }

This value typechecks even though the name, email, zoom ID, and session list are empty. It also claims that the attendee is remote while retaining on-site arrival and meal information. The type has no way to describe which combinations are meaningful.

</div>

<div class="section">

## Invariants Inside the Domain

We instead describe the application data itself. Lean makes the attendance alternatives and session choices explicit constructors, then records the facts needed for values that the rest of the application may trust.

    structure NonemptyString where
      value : String
      nonempty : value ≠ "" := by simp

    inductive Attendance where
      | remote (zoomId : NonemptyString)
      | onSite (arrival : ArrivalDay) (meals : MealChoice)

    structure ChosenSessions where
      values : List Session
      nonempty : values ≠ [] := by simp
      nodup : values.Nodup := by simp

    structure Registration where
      name : NonemptyString
      email : NonemptyString
      attendance : Attendance
      sessions : ChosenSessions

These are dependent types: the type of a later field refers to the value of an earlier field. In `NonemptyString`, the proof field has type `value ≠ ""`; in `ChosenSessions`, the proofs refer to that exact `values` list. The stored evidence therefore describes this particular string or list, not an unrelated Boolean checked somewhere else.

Requiring a `Registration` makes invalid states unavailable to downstream functions. A caller cannot construct a remote attendee without a nonempty zoom ID, an on-site attendee cannot omit arrival or meals, and an empty or duplicate session selection cannot inhabit `ChosenSessions`. The remaining work is at the boundary: JSON must be checked before it can be turned into one of these trusted values.

<div class="box note">

### Stage 1 boundary

The module `LeanJsonVerifier.Stages.Stage01Domain` only models trusted data. Dependent types let the model enforce validity at the type level, so application code does not have to repeatedly defend against the invalid record shown above. It has no parser and no JSON checker yet. The next stage implements a simple boundary check directly.

</div>

</div>

</div>

[Contents](../../specification-oriented-programming.md)<a href="02-fixed-registration.md" class="next">Next: Stage 2: fixed decoder</a>

</div>
