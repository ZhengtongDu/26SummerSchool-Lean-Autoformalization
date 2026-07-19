import Lean.Data.Json.Elab
import LeanJsonVerifier.Stages.Stage01Domain

namespace LeanJsonVerifier.Stage03

open LeanJsonVerifier.Stage01

abbrev VerifyM (α : Type) := OptionT (ReaderM Lean.Json) α

def runVerifyM {α : Type} (spec : VerifyM α) (json : Lean.Json) : Option α :=
  spec.run json

def objectHasOnly (object : Std.TreeMap.Raw String Lean.Json) (keys : List String) : Bool :=
  object.foldl (init := true) fun valid key _ => valid && keys.contains key

def verify {α : Type} (json : Lean.Json) (spec : VerifyM α) : VerifyM α :=
  withReader (fun _ => json) spec

def valueAtKey (object : Std.TreeMap.Raw String Lean.Json) (key : String) : VerifyM Lean.Json :=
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

def nullPayloadTag : VerifyM String := do
  let (tag, payload) ← tagAndPayload
  match payload with
  | .null => pure tag
  | _ => failure

def arrivalDay : VerifyM ArrivalDay := do
  let tag ← nullPayloadTag
  match tag with
  | "friday" => pure .friday
  | "saturday" => pure .saturday
  | _ => failure

def mealChoice : VerifyM MealChoice := do
  let tag ← nullPayloadTag
  match tag with
  | "standard" => pure .standard
  | "vegetarian" => pure .vegetarian
  | "vegan" => pure .vegan
  | _ => failure

def session : VerifyM Session := do
  let tag ← nullPayloadTag
  match tag with
  | "foundations" => pure .foundations
  | "dependentTypes" => pure .dependentTypes
  | "automation" => pure .automation
  | _ => failure

def nonemptyString : VerifyM NonemptyString := do
  let json ← read
  match json with
  | .str value =>
    if nonempty : value ≠ "" then
      pure { value, nonempty }
    else
      failure
  | _ => failure

def onSitePayload : VerifyM (ArrivalDay × MealChoice) := do
  let json ← read
  match json with
  | .obj payload =>
    if objectHasOnly payload ["arrival", "meals"] then
      let arrivalJson ← valueAtKey payload "arrival"
      let mealsJson ← valueAtKey payload "meals"
      let arrival ← verify arrivalJson arrivalDay
      let meals ← verify mealsJson mealChoice
      pure (arrival, meals)
    else
      failure
  | _ => failure

def attendance : VerifyM Attendance := do
  let (tag, payload) ← tagAndPayload
  match tag with
  | "remote" =>
    let zoomId ← verify payload nonemptyString
    pure (.remote zoomId)
  | "onSite" =>
    let (arrival, meals) ← verify payload onSitePayload
    pure (.onSite arrival meals)
  | _ => failure

def chosenSessions : VerifyM ChosenSessions := do
  let json ← read
  match json with
  | .arr sessions =>
    let values ← sessions.toList.mapM fun sessionJson => verify sessionJson session
    if nonempty : values ≠ [] then
      if nodup : values.Nodup then
        pure { values, nonempty, nodup }
      else
        failure
    else
      failure
  | _ => failure

/-- A direct registration decoder whose local JSON value is carried by `VerifyM`. -/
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

def verifyRegistration (json : Lean.Json) : Option Registration :=
  runVerifyM registration json

def validOnSiteRegistration : Lean.Json :=
  json% {
    name : "Ada",
    email : "ada@example.edu",
    attendance : {
      tag : "onSite",
      payload : {
        arrival : { tag : "friday", payload : null },
        meals : { tag : "vegetarian", payload : null }
      }
    },
    sessions : [
      { tag : "foundations", payload : null },
      { tag : "dependentTypes", payload : null }
    ]
  }

def validRemoteRegistration : Lean.Json :=
  json% {
    name : "Grace",
    email : "grace@example.edu",
    attendance : { tag : "remote", payload : "https://example.edu/room" },
    sessions : [{ tag : "foundations", payload : null }]
  }

def validOnSiteValue : Registration := {
  name := { value := "Ada" }
  email := { value := "ada@example.edu" }
  attendance := .onSite .friday .vegetarian
  sessions := { values := [.foundations, .dependentTypes] }
}

def validRemoteValue : Registration := {
  name := { value := "Grace" }
  email := { value := "grace@example.edu" }
  attendance := .remote { value := "https://example.edu/room" }
  sessions := { values := [.foundations] }
}

def validWithValue (json : Lean.Json) (expected : Registration) : Bool :=
  verifyRegistration json == some expected

example : validWithValue validOnSiteRegistration validOnSiteValue = true := by native_decide

example : validWithValue validRemoteRegistration validRemoteValue = true := by native_decide

example : (verifyRegistration <| json% {
  name : "Ada",
  email : "ada@example.edu",
  attendance : { tag : "remote", payload : "https://example.edu/room" }
}).isNone = true := by native_decide

example : (verifyRegistration <| json% {
  name : "Ada",
  email : "ada@example.edu",
  attendance : { tag : "remote", payload : "https://example.edu/room" },
  sessions : [{ tag : "foundations", payload : null }],
  nickname : "A"
}).isNone = true := by native_decide

example : (verifyRegistration <| json% {
  name : true,
  email : "ada@example.edu",
  attendance : { tag : "remote", payload : "https://example.edu/room" },
  sessions : [{ tag : "foundations", payload : null }]
}).isNone = true := by native_decide

example : (verifyRegistration <| json% {
  name : "Ada",
  email : "ada@example.edu",
  attendance : { tag : "hybrid", payload : null },
  sessions : [{ tag : "foundations", payload : null }]
}).isNone = true := by native_decide

example : (verifyRegistration <| json% {
  name : "Ada",
  email : "ada@example.edu",
  attendance : { tag : "remote", payload : null },
  sessions : [{ tag : "foundations", payload : null }]
}).isNone = true := by native_decide

example : (verifyRegistration <| json% {
  name : "Ada",
  email : "ada@example.edu",
  attendance : { tag : "remote", payload : "https://example.edu/room" },
  sessions : [
    { tag : "foundations", payload : null },
    { tag : "foundations", payload : null }
  ]
}).isNone = true := by native_decide

end LeanJsonVerifier.Stage03
