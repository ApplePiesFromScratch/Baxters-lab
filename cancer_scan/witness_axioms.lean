-- cancer scan witness: what propext / Quot.sound admit and refuse
theorem propext_witness : True = (0 = 0) := propext (iff_of_true trivial rfl)
#print axioms propext_witness
-- rfl refuses the same equality definitionally (commented: would not compile)
-- theorem rfl_witness : True = (0 = 0) := rfl
theorem quot_witness (r : Nat -> Nat -> Prop) (h : r 1 2) :
    Quot.mk r 1 = Quot.mk r 2 := Quot.sound h
#print axioms quot_witness
