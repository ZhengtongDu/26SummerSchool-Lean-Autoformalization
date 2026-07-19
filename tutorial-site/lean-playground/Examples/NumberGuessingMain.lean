import Chapter0.NumberGuessing

open Chapter0.NumberGuessing

-- The web example fixes the secret at 42 so the supplied stdin is reproducible.
def main : IO Unit := do
  IO.println "Secret fixed at 42 for this local run."
  play 42 7
