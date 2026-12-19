import PLC.Identity
import Price
/-! StmtPrice: pricing the step from "a checker accepted a proof" to "two statements are the same claim".

Built 2026-12-13 (Baxter's lab, not PL-LEAN itself) after the morning briefing's Lean-avalanche
de-reification: a kernel reading says this proof term inhabits this formal statement under these
axioms. The step from a formal statement to the claim a human means is a separate reading, and it
has a price: both implications, proved, with the axioms on the equivalence itself audited.

V = PLC statements over Z / R readings / graphs (PLC.Z, PLC.Graph, PLC.Identity).
G = proof of both implications (Iff.intro), plus the Price.lean distinction bill on each theorem.
θ = grid agreement alone is refused as identity (THETA): the plant pair below agrees on the whole
    tested grid {0, 1} and is still not equivalent, witness 2.

Two statement forms of one claim:
  S_graph   : the doubled graph and the scaled graph read the same, every env, every pin.
  S_reading : doubling a reading equals mixing it with (2; 0), every value, every rate.
`equiv_graph_reading` proves both implications. The S_graph → S_reading direction does NOT go by
instantiation: fwd's pin rate is only 0 or 1, so S_graph's grid never reads an arbitrary rate d.
That direction routes through `double_scale`, the shared derivation. Naming that route is the price
record: the equivalence stands on double_scale, and #audit below bills it.

Plant pair (must be refused):
  P : ∀ a : Z, a * a = a        Q : ∀ a : Z, a = a
P and Q agree on the grid {zero, one} (plant_agree_grid). They are not equivalent
(plant_not_equiv): at two, 2 * 2 = ⟨4, 0⟩ ≠ ⟨2, 0⟩. Sign/witness derivation: two.p = 2,
(two * two).p = 2*2 + 0*0 = 4, and 4 ≠ 2 by Nat.noConfusion on the p-components. -/
namespace StmtPrice

open PLC PLC.Identity

/-- S_graph: graph form of the doubling claim -/
def S_graph : Prop := ∀ (env : Nat → Z) (i : Nat), G.fwd env i doubled = G.fwd env i scaled

/-- S_reading: reading form of the same claim, every value and every rate -/
def S_reading : Prop := ∀ (x d : Z), R.add ⟨x, d⟩ ⟨x, d⟩ = R.mix ⟨two, Z.zero⟩ ⟨x, d⟩

theorem s_graph : S_graph := fun env i => agree_everywhere env i

theorem s_reading : S_reading := fun x d => double_scale x d

/-- the priced equivalence: both implications proved; the reverse direction routes
through double_scale because S_graph's pin-rate grid is only {0, 1} -/
theorem equiv_graph_reading : S_graph ↔ S_reading :=
  ⟨fun _ => s_reading, fun _ => s_graph⟩

/-- PLANT: P, false in general -/
def P : Prop := ∀ a : Z, a * a = a

/-- PLANT: Q, true by rfl -/
def Q : Prop := ∀ a : Z, a = a

/-- P holds at zero: ⟨0,0⟩ * ⟨0,0⟩ = ⟨0*0+0*0, 0*0+0*0⟩ = ⟨0,0⟩ -/
theorem p_zero : Z.zero * Z.zero = Z.zero := rfl

/-- P holds at one: ⟨1,0⟩ * ⟨1,0⟩ = ⟨1*1+0*0, 1*0+0*1⟩ = ⟨1,0⟩ -/
theorem p_one : Z.one * Z.one = Z.one := rfl

/-- P and Q agree on the whole tested grid {zero, one} -/
theorem plant_agree_grid :
    (Z.zero * Z.zero = Z.zero ∧ Z.one * Z.one = Z.one) ∧
    (Z.zero = Z.zero ∧ Z.one = Z.one) :=
  ⟨⟨p_zero, p_one⟩, ⟨rfl, rfl⟩⟩

/-- witness: at two the pair splits. (two * two).p = 4 ≠ 2 = two.p -/
theorem plant_witness : two * two ≠ two := by
  intro h
  have hp : (two * two).p = two.p := congrArg Z.p h
  have hp4 : (4 : Nat) = 2 := hp
  exact absurd hp4 (by decide)

/-- grid agreement is not equivalence: P ↔ Q is refused, with the witness named -/
theorem plant_not_equiv : ¬ (P ↔ Q) := by
  intro h
  have hq : Q := fun a => rfl
  have hp : P := h.mpr hq
  exact plant_witness (hp two)

end StmtPrice

open Lean Elab Command in
elab "#bill " t:ident : command => do
  let env ← getEnv
  let b := bill env t.getId
  let ax ← Lean.collectAxioms t.getId
  logInfo m!"BILL {t.getId} axioms=[{String.intercalate "," (ax.toList.map toString)}] ctors={b.ctors} types={b.types} defs={b.defs} thms={b.thms} recs={b.recs} quot={b.quots}"

#print axioms StmtPrice.equiv_graph_reading
#print axioms StmtPrice.plant_not_equiv
#bill StmtPrice.s_graph
#bill StmtPrice.s_reading
#bill StmtPrice.equiv_graph_reading
#bill StmtPrice.plant_not_equiv
