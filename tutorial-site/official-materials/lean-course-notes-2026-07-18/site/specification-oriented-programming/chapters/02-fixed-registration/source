import Lean.Data.Json.Elab
import Lean.Data.Json.Parser
import LeanJsonVerifier.Stages.Stage01Domain

namespace LeanJsonVerifier.Stage02

open LeanJsonVerifier.Stage01

def objectHasOnly (object : Std.TreeMap.Raw String Lean.Json) (keys : List String) : Bool :=
  object.foldl (init := true) fun valid key _ => valid && keys.contains key

def tagAndPayload? : Lean.Json → Option (String × Lean.Json)
  | .obj object =>
    if objectHasOnly object ["tag", "payload"] then
      match object.get? "tag", object.get? "payload" with
      | some (.str tag), some payload => some (tag, payload)
      | _, _ => none
    else
      none
  | _ => none

def nullPayloadTag? (json : Lean.Json) : Option String :=
  match tagAndPayload? json with
  | some (tag, .null) => some tag
  | _ => none

def arrivalDay? (json : Lean.Json) : Option ArrivalDay :=
  match nullPayloadTag? json with
  | some "friday" => some .friday
  | some "saturday" => some .saturday
  | _ => none

def mealChoice? (json : Lean.Json) : Option MealChoice :=
  match nullPayloadTag? json with
  | some "standard" => some .standard
  | some "vegetarian" => some .vegetarian
  | some "vegan" => some .vegan
  | _ => none

def session? (json : Lean.Json) : Option Session :=
  match nullPayloadTag? json with
  | some "foundations" => some .foundations
  | some "dependentTypes" => some .dependentTypes
  | some "automation" => some .automation
  | _ => none

def nonemptyString? : Lean.Json → Option NonemptyString
  | .str value =>
    if nonempty : value ≠ "" then
      some { value := value, nonempty := nonempty }
    else
      none
  | _ => none

def onSitePayload? : Lean.Json → Option (ArrivalDay × MealChoice)
  | .obj payload =>
    if objectHasOnly payload ["arrival", "meals"] then
      match payload.get? "arrival", payload.get? "meals" with
      | some arrival, some meals =>
        match arrivalDay? arrival, mealChoice? meals with
        | some arrival, some meals => some (arrival, meals)
        | _, _ => none
      | _, _ => none
    else
      none
  | _ => none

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

def chosenSessions? : Lean.Json → Option ChosenSessions
  | .arr sessions =>
    match sessions.toList.mapM session? with
    | some values =>
      if nonempty : values ≠ [] then
        if nodup : values.Nodup then
          some { values := values, nonempty := nonempty, nodup := nodup }
        else
          none
      else
        none
    | none => none
  | _ => none

/-- A first, deliberately direct verifier for exactly one registration payload shape. -/
def verifyRegistration : Lean.Json → Option Registration
  | .obj object =>
    if objectHasOnly object ["name", "email", "attendance", "sessions"] then
      match object.get? "name", object.get? "email", object.get? "attendance", object.get? "sessions" with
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

/-- Parse registration JSON text and run the fixed verifier. -/
def verifyText (text : String) : Option Registration :=
  match Lean.Json.parse text with
  | .ok json => verifyRegistration json
  | .error _ => none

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

end LeanJsonVerifier.Stage02
