namespace LeanJsonVerifier.Stage01

/-- A loose representation that accepts combinations the application does not mean. -/
structure BadRegistration where
  name : String
  email : String
  remote : Bool
  zoomId : String
  arrival : String
  meals : String
  sessions : List String

def invalidBadRegistration : BadRegistration := {
  name := ""
  email := ""
  remote := true
  zoomId := ""
  arrival := "friday"
  meals := "vegan"
  sessions := []
}

/-- The two days on which an on-site attendee can arrive. -/
inductive ArrivalDay where
  | friday
  | saturday
deriving DecidableEq, Repr

/-- The meal selection collected for an on-site attendee. -/
inductive MealChoice where
  | standard
  | vegetarian
  | vegan
deriving DecidableEq, Repr

/-- A summer-school session that an attendee can choose. -/
inductive Session where
  | foundations
  | dependentTypes
  | automation
deriving DecidableEq, Repr

/-- A name whose nonemptiness is recorded in its type. -/
structure NonemptyString where
  value : String
  nonempty : value ≠ "" := by simp
deriving Repr, DecidableEq

/-- Remote attendees need no further details; on-site attendees need arrival and meal choices. -/
inductive Attendance where
  | remote (zoomId : NonemptyString)
  | onSite (arrival : ArrivalDay) (meals : MealChoice)
deriving Repr, DecidableEq

/-- At least one distinct session has been chosen. -/
structure ChosenSessions where
  values : List Session
  nonempty : values ≠ [] := by simp
  nodup : values.Nodup := by simp
deriving DecidableEq

/-- The fully typed value that the later JSON checker will protect at the boundary. -/
structure Registration where
  name : NonemptyString
  email : NonemptyString
  attendance : Attendance
  sessions : ChosenSessions
deriving DecidableEq

def exampleRegistration : Registration := {
  name := { value := "Ada" }
  email := { value := "ada@example.edu" }
  attendance := .onSite .friday .vegetarian
  sessions :=
    { values := [.foundations, .dependentTypes] }
}

end LeanJsonVerifier.Stage01
