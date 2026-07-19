import Chapter0.ListsAndFold

open Chapter0.ListsAndFold

def main : IO Unit := do
  IO.println s!"factorial 5 = {factorial 5}"
  IO.println s!"revFold = {revFold [1, 2, 3, 4]}"
  IO.println s!"evens = {filterFold (fun n => n % 2 == 0) [1, 2, 3, 4, 5, 6]}"
