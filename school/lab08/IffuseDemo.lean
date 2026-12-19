import Price
/-! School lab 08, error 1 coded intentionally: the unlinked iff.
Both theorems below type-check. The kernel cannot tell them apart.
Only reading the proof term (premise use) can. #iffuse does that. -/

namespace Lab08

theorem s_fwd : ∀ n : Nat, n + 0 = n := fun n => Nat.add_zero n
theorem s_back : ∀ n : Nat, n + 0 = n := fun n => Nat.add_zero n

/-- UNLINKED (the error): each direction throws its premise away.
    This proof would join S_fwd to 2 + 2 = 4 just as well. -/
theorem iff_unlinked : (∀ n : Nat, n + 0 = n) ↔ (∀ n : Nat, n + 0 = n) :=
  ⟨fun _ => s_back, fun _ => s_fwd⟩

/-- LINKED (the fix shape): each direction carries its premise across. -/
theorem iff_linked : (∀ n : Nat, n + 0 = n) ↔ (∀ n : Nat, n + 0 = n) :=
  ⟨fun h => h, fun h => h⟩

end Lab08

#iffuse Lab08
