import PLC.Z
import PLC.Div
import PLCTac
import Price
/-! StmtPriceTorture: price race + axiom plants for StmtPrice (lab only, compiles against PL-LEAN oleans).

Sealed bars (written before the run, 2026-12-13):
 T1. sq_add by Z lemmas and sq_add by components+plring both prove the SAME claim
     (a+b)*(a+b) = a*a + (a*b + a*b) + b*b, both axiom-free; their Price bills differ
     (component route bills the Ring reflection constants, lemma route bills Z lemmas).
     Falsifier: either bill carries an axiom, or bills are identical (then the race
     measures nothing and the claim "forms have different prices" is OPEN, not shown).
 T2. Form B (a*a + b*b) + (a*b + b*a) is the same claim in commuted dress; the Iff between
     form A and form B statements is axiom-free. Falsifier: axiom on the Iff.
 T3. maxN+minN (own recursion, induction) is axiom-free; the core-lemma route to
     Nat.max+Nat.min=a+b bills whatever core bills (expected: propext via eq_self, per
     PLC.Nat's header warning). Falsifier: core route axiom-free AND bill <= own route
     (then "core is dearer" is dead; report the numbers either way).
 T4. Axiom plants: funext Eq and propext Eq and Quot.sound equality must each bill their
     axiom (axioms non-empty); the ∀/Iff versions of the same claims bill []. A checker
     that calls any plant axiom-free is fooled. Falsifier: a plant bill with axioms=[].
 T5. weigh_diff_sq holds (weigh form of a^2-b^2=(a+b)(a-b)); the pair-equality form is
     FALSE, refused with witness a=b=one: LHS pair ⟨2,2⟩, RHS pair ⟨1,1⟩, weigh 2+1=1+2.
     Sign/component derivation: a=b=⟨1,0⟩; a+b=⟨2,0⟩; neg b=⟨0,1⟩; a+neg b=⟨1,1⟩;
     prod p=2*1+0*1=2, n=2*1+0*1=2; a*a=⟨1,0⟩; neg(b*b)=⟨0,1⟩; sum=⟨1,1⟩.
     Falsifier: pair-equality proved (then weigh/pair distinction collapses here).
 T6. PLC.Div.hidden_refusal bills axiom-free (refusal semantics already paid in PL-LEAN;
     the Python mirror is the side with no refusal semantics — see check_torture.py).
-/
namespace StmtPriceTorture

open PLC

theorem right_distrib (a b c : Z) : (a + b) * c = a * c + b * c := by
  rw [Z.mul_comm (a + b) c, Z.left_distrib, Z.mul_comm c a, Z.mul_comm c b]

/-- Form A by Z ring lemmas -/
theorem sq_add_lemmas (a b : Z) : (a + b) * (a + b) = a * a + (a * b + a * b) + b * b := by
  rw [right_distrib, Z.left_distrib, Z.left_distrib, Z.mul_comm b a]
  -- (a*a + a*b) + (a*b + b*b) = a*a + (a*b + a*b) + b*b
  rw [Z.add_assoc (a * a) (a * b) (a * b + b * b), ← Z.add_assoc (a * b) (a * b) (b * b),
    Z.add_assoc (a * a) (a * b + a * b) (b * b)]

/-- Form A by components + plring (Ring reflection route) -/
theorem sq_add_comp (a b : Z) : (a + b) * (a + b) = a * a + (a * b + a * b) + b * b := by
  apply Z.mk_eq
  · show (a.p + b.p) * (a.p + b.p) + (a.n + b.n) * (a.n + b.n)
        = (a.p * a.p + a.n * a.n) + ((a.p * b.p + a.n * b.n) + (a.p * b.p + a.n * b.n))
          + (b.p * b.p + b.n * b.n)
    plring
  · show (a.p + b.p) * (a.n + b.n) + (a.n + b.n) * (a.p + b.p)
        = (a.p * a.n + a.n * a.p) + ((a.p * b.n + a.n * b.p) + (a.p * b.n + a.n * b.p))
          + (b.p * b.n + b.n * b.p)
    plring

/-- Form B: commuted dress, same claim -/
theorem sq_add_B (a b : Z) : (a + b) * (a + b) = (a * a + b * b) + (a * b + b * a) := by
  rw [sq_add_lemmas, Z.mul_comm b a]
  -- a*a + (a*b + a*b) + b*b = (a*a + b*b) + (a*b + a*b)
  rw [Z.add_assoc (a * a) (a * b + a * b) (b * b), Z.add_comm (a * b + a * b) (b * b),
    ← Z.add_assoc]

def S_sqA : Prop := ∀ a b : Z, (a + b) * (a + b) = a * a + (a * b + a * b) + b * b
def S_sqB : Prop := ∀ a b : Z, (a + b) * (a + b) = (a * a + b * b) + (a * b + b * a)

theorem equiv_sqAB : S_sqA ↔ S_sqB :=
  ⟨fun _ => sq_add_B, fun _ => sq_add_lemmas⟩

/-! max/min: own recursion vs core -/
def maxN : Nat → Nat → Nat
  | 0, b => b
  | a + 1, 0 => a + 1
  | a + 1, b + 1 => maxN a b + 1

def minN : Nat → Nat → Nat
  | 0, _ => 0
  | _ + 1, 0 => 0
  | a + 1, b + 1 => minN a b + 1

theorem maxN_add_minN : ∀ a b : Nat, maxN a b + minN a b = a + b
  | 0, b => by
    show b + 0 = 0 + b
    rw [N.zero_add, N.add_zero]
  | a + 1, 0 => rfl
  | a + 1, b + 1 => by
    show (maxN a b + 1) + (minN a b + 1) = (a + 1) + (b + 1)
    rw [N.add_add_add_comm (maxN a b) 1 (minN a b) 1, maxN_add_minN a b,
      N.add_add_add_comm a b 1 1]

/-- core route: same reading, core's max/min and core's lemmas -/
theorem max_add_min_core (a b : Nat) : Nat.max a b + Nat.min a b = a + b := by
  show max a b + min a b = a + b
  by_cases h : a ≤ b
  · rw [Nat.max_eq_right h, Nat.min_eq_left h, Nat.add_comm]
  · have h2 : b ≤ a := Nat.le_of_not_le h
    rw [Nat.max_eq_left h2, Nat.min_eq_right h2]

/-! Axiom plants -/
theorem double_pointwise : ∀ a : Nat, a + a = 2 * a := by
  intro a
  show a + a = (1 + 1) * a
  rw [N.succ_mul, N.one_mul]

/-- PLANT funext: function equality from pointwise agreement -/
theorem double_funext : (fun a : Nat => a + a) = (fun a : Nat => 2 * a) :=
  funext double_pointwise

theorem refl_iff_true : (∀ a : Nat, a = a) ↔ True :=
  ⟨fun _ => trivial, fun _ a => rfl⟩

/-- PLANT propext: Prop equality from Iff -/
theorem refl_propext : (∀ a : Nat, a = a) = True :=
  propext refl_iff_true

/-- PLANT Quot.sound: quotient equality from relation -/
theorem quot_plant : Quot.mk (fun a b : Nat => a % 2 = b % 2) 2 = Quot.mk _ 4 :=
  Quot.sound rfl

/-! weigh vs pair equality for a^2-b^2 -/
theorem weigh_diff_sq (a b : Z) :
    Z.weigh ((a + b) * (a + Z.neg b)) (a * a + Z.neg (b * b)) := by
  -- components (derived, checked at a=b=one: LHS.p=2, RHS.n=1, RHS.p=1, LHS.n=2; 2+1=1+2):
  -- neg swaps components, so (neg (b*b)).n = (b*b).p = b.p*b.p + b.n*b.n
  show ((a.p + b.p) * (a.p + b.n) + (a.n + b.n) * (a.n + b.p))
        + ((a.p * a.n + a.n * a.p) + (b.p * b.p + b.n * b.n))
      = ((a.p * a.p + a.n * a.n) + (b.p * b.n + b.n * b.p))
        + ((a.p + b.p) * (a.n + b.p) + (a.n + b.n) * (a.p + b.n))
  plring

/-- PLANT: pair-equality form is false. Witness a=b=one: LHS ⟨2,2⟩ ≠ ⟨1,1⟩ RHS -/
theorem pair_diff_sq_refused : ¬ (∀ a b : Z, (a + b) * (a + Z.neg b) = a * a + Z.neg (b * b)) := by
  intro h
  have hp : (2 : Nat) = 1 := congrArg Z.p (h Z.one Z.one)
  exact absurd hp (by decide)

end StmtPriceTorture

open Lean Elab Command in
elab "#bill " t:ident : command => do
  let env ← getEnv
  let b := bill env t.getId
  let ax ← Lean.collectAxioms t.getId
  logInfo m!"BILL {t.getId} axioms=[{String.intercalate "," (ax.toList.map toString)}] ctors={b.ctors} types={b.types} defs={b.defs} thms={b.thms} recs={b.recs} quot={b.quots}"

#bill StmtPriceTorture.sq_add_lemmas
#bill StmtPriceTorture.sq_add_comp
#bill StmtPriceTorture.sq_add_B
#bill StmtPriceTorture.equiv_sqAB
#bill StmtPriceTorture.maxN_add_minN
#bill StmtPriceTorture.max_add_min_core
#bill StmtPriceTorture.double_pointwise
#bill StmtPriceTorture.double_funext
#bill StmtPriceTorture.refl_iff_true
#bill StmtPriceTorture.refl_propext
#bill StmtPriceTorture.quot_plant
#bill StmtPriceTorture.weigh_diff_sq
#bill StmtPriceTorture.pair_diff_sq_refused
#bill PLC.GD.hidden_refusal
