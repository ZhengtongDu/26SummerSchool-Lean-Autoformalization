import Chapter0.ProofsAndVec

open Chapter0.ProofsAndVec

#check add_comm
#check concat_assoc
#check Vec.append

example : swapPair (7, -3) = (-3, 7) := rfl

example :
    Vec.append (.cons "a" .nil) (.cons "b" .nil)
      = .cons "a" (.cons "b" .nil) := rfl
