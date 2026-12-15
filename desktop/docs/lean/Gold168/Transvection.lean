/-
  GOLD168 formalisation — Part 3: the transvection τ (FORMAL_PROOFS Theorem 7).
  STATUS: SOURCE ONLY — NOT COMPILED (see ../VERIFICATION_STATUS.md).
-/
import Gold168.Basic

namespace Gold168

set_option maxRecDepth 200000
set_option maxHeartbeats 0

/-- τ(y) = y ⊕ ((y ≫ 1) & 1): bit 1 is added into bit 0. -/
def tau (a : Nat) : Nat := a ^^^ ((a / 2) % 2)

theorem tau_involution_chk : allBelow 128 (fun a => tau (tau a) == a) = true := by decide

theorem tau_involution : ∀ a, a < 128 → tau (tau a) = a := by
  intro a ha
  have h := allBelow_spec tau_involution_chk a ha
  simpa using h

theorem tau_closed_chk : allBelow 128 (fun a => decide (tau a < 128)) = true := by decide

theorem tau_gf2_linear_chk :
    allBelow 128 (fun a => allBelow 128 (fun b => tau (a ^^^ b) == (tau a ^^^ tau b))) = true := by
  decide

theorem tau_zero_nonzero_chk : allBelow 128 (fun a => (tau a == 0) == (a == 0)) = true := by decide

theorem tau_fixed_set_chk :
    allBelow 128 (fun a => (tau a == a) == ((a / 2) % 2 == 0)) = true := by decide

theorem tau_fixed_count : ((List.range 128).filter (fun a => tau a == a)).length = 64 := by decide

/-- τ is not 𝔽-linear: τ(2·1) = 3 but 2·τ(1) = 2. -/
theorem tau_not_field_linear : tau (mul 2 1) ≠ mul 2 (tau 1) := by decide

end Gold168
