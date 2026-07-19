import Chapter0.MonadsAndDo

open Chapter0.MonadsAndDo

def main : IO Unit := do
  IO.println s!"ratioDo 10 4 = {repr (ratioDo "10" "4")}"
  IO.println s!"ratioDo 10 0 = {repr (ratioDo "10" "0")}"
  IO.println s!"chaseDo = {repr (chaseDo [1, 2, 3, 4, 5, 0] 0)}"
