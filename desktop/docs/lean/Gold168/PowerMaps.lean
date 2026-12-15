/-
  GOLD168 formalisation — Part 2: power maps x^e (FORMAL_PROOFS Theorems 2, 3, 4, 5).
  STATUS: SOURCE ONLY — NOT COMPILED (see ../VERIFICATION_STATUS.md).
-/
import Gold168.Basic

namespace Gold168

set_option maxRecDepth 200000
set_option maxHeartbeats 0

/-! ## Theorem 2: inverse pairs (both directions) -/

theorem cube_inv_chk : allBelow 128 (fun a => gpow (gpow a 3) 85 == a) = true := by decide
theorem inv_cube_chk : allBelow 128 (fun a => gpow (gpow a 85) 3 == a) = true := by decide
theorem pair_11_104_chk : allBelow 128 (fun a => gpow (gpow a 11) 104 == a) = true := by decide
theorem pair_23_116_chk : allBelow 128 (fun a => gpow (gpow a 23) 116 == a) = true := by decide
theorem pair_126_126_chk : allBelow 128 (fun a => gpow (gpow a 126) 126 == a) = true := by decide

/-- S⁻¹ ∘ S = id on 𝔽, as a ∀-statement. -/
theorem cube_left_inverse : ∀ a, a < 128 → gpow (gpow a 3) 85 = a := by
  intro a ha
  have h := allBelow_spec cube_inv_chk a ha
  simpa using h

/-- S ∘ S⁻¹ = id on 𝔽. -/
theorem cube_right_inverse : ∀ a, a < 128 → gpow (gpow a 85) 3 = a := by
  intro a ha
  have h := allBelow_spec inv_cube_chk a ha
  simpa using h

/-! ## Theorem 4: Gold identity (y + a)^3 = y^3 + a·y^2 + a^2·y + a^3 -/

theorem gold_identity_chk :
    allBelow 128 (fun a => allBelow 128 (fun y =>
      gpow (y ^^^ a) 3 ==
        (gpow y 3 ^^^ mul a (gpow y 2) ^^^ mul (gpow a 2) y ^^^ gpow a 3))) = true := by decide

/-! ## Theorem 5: fixed points and cycle lengths -/

theorem cube_fixed_points_chk : allBelow 128 (fun a => (gpow a 3 == a) == decide (a ≤ 1)) = true := by
  decide

/-- Length of the orbit of `a` under x ↦ x^e (search bounded by `fuel`; returns 0 if not found). -/
def orbitLen (e : Nat) (a : Nat) : Nat → Nat → Nat → Nat
  | 0,        _, _ => 0
  | fuel + 1, x, k => let y := gpow x e; if y == a then k else orbitLen e a fuel y (k + 1)

def cycleLen (e a : Nat) : Nat := orbitLen e a 200 a 1

theorem cycles_cube_chk : allBelow 128 (fun a => a ≤ 1 || cycleLen 3 a == 126) = true := by
  native_decide
theorem cycles_11_chk : allBelow 128 (fun a => a ≤ 1 || cycleLen 11 a == 63) = true := by
  native_decide
theorem cycles_126_chk : allBelow 128 (fun a => a ≤ 1 || cycleLen 126 a == 2) = true := by
  native_decide

/-! ## Theorem 3 (equality part): algebraic degree via the Möbius transform

  Output bit j of x^e, as a Boolean function of the 7 input bits, has algebraic normal form
  coefficient at monomial u equal to ⊕_{x ⊆ u} bit_j(x^e). Its degree is the largest popcount
  of a u with coefficient 1. -/

def popcount : Nat → Nat → Nat
  | 0,     _ => 0
  | n + 1, x => (x % 2) + popcount n (x / 2)

def bitOf (x j : Nat) : Bool := (x >>> j) % 2 == 1

def anfCoeff (e j u : Nat) : Bool :=
  (List.range 128).foldl (fun acc x => if x &&& u == x then xor acc (bitOf (gpow x e) j) else acc) false

def coordDegree (e j : Nat) : Nat :=
  (List.range 128).foldl (fun m u => if anfCoeff e j u then max m (popcount 7 u) else m) 0

def algDegree (e : Nat) : Nat := (List.range 7).foldl (fun m j => max m (coordDegree e j)) 0

theorem degrees_chk :
    (algDegree 3 == 2 && algDegree 85 == 4 && algDegree 11 == 3 && algDegree 104 == 3 &&
     algDegree 23 == 4 && algDegree 116 == 4 && algDegree 126 == 6) = true := by native_decide

end Gold168
