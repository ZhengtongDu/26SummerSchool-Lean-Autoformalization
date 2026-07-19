import Chapter0.TutorialModules

open TutorialModules

#check Basics.double
#check Data.Expr
#check Data.Vec.append
#check Effects.ratio

example : Data.eval (.add (.lit 2) (.mul (.lit 3) (.lit 4))) = 14 := by
  rfl

#guard Effects.ratio "10" "4" == some 2
