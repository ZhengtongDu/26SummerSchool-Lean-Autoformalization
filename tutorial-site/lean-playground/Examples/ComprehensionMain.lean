import Chapter0.Comprehension

open Chapter0.Comprehension

def main : IO Unit := do
  IO.println s!"products = {products [1, 2] [10, 20]}"
  IO.println s!"diagonal = {guardedPairs [-2, -1, 0, 1, 2] [-2, -1, 0, 1, 2]}"
  IO.println s!"truth-table rows = {truthTable.length}"
